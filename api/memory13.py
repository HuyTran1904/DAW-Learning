"""Private, opt-in review notebook. No user files, prompts or provider access."""
from __future__ import annotations

from contextlib import closing
from hashlib import sha256
from pathlib import Path
import secrets
import sqlite3
import time
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from pydantic import Field

from coach.rubric75 import Goal, references, decode, compare
from .classroom import Model

router = APIRouter(prefix="/practice-memory")
Skill = Literal["hats","voices","hook","dynamics"]
DAY = 86_400_000


class Attempt(Model):
    kind: Goal
    at: int = Field(ge=0,le=8640000000000000)
    revision: str = Field(pattern="^[a-f0-9]{20}$")
    fingerprint: str = Field(pattern="^[a-f0-9]{32}$")
    mode: Literal["guided","independent","sample","imported","expressive"]
    finding: str = Field(pattern="^b[1-4]-(v[123]|grid|entry)$")
    value: int = Field(ge=-7680,le=7680)
    unit: Literal["bán âm","nhát lệch, thiếu hoặc thừa","tick"]
    review: Literal["new","48h","7d"]
    confidence: Literal["measured","unverified"]
    code: Literal["different","match","describe"]


class Archive(Model):
    version: Literal[1] = 1
    owner: str = Field(pattern="^[a-f0-9]{64}$")
    preference: Skill | None = None
    attempts: list[Attempt] = Field(default_factory=list,max_length=500)


class PracticeBook13(Archive):
    token: str = ""
    saving: bool = False
    personalize: bool = False
    skip_until: int = 0


class Plan13(Model):
    skill: Skill
    reason: str
    exercise: str
    check: str
    due: list[int]
    independent: int


class View13(Model):
    book: PracticeBook13
    plan: Plan13 | None


class Command13(Model):
    owner: str = Field(pattern="^[a-f0-9]{64}$")
    token: str = Field(default="",pattern="^(?:[a-f0-9]{32})?$")
    action: Literal["read","start","stop","suggest","pause","skip","choose","forget","erase","restore"]
    skill: Skill | None = None
    backup: Archive | None = None


DRILLS = {
    "hats": ("Gõ hai nhát mỗi phách ở ba ô đầu. Riêng phách cuối ô 4, chia thành bốn nhát. Giữ lực đều.",
             "Solo hi-hat, so đầu nốt ở 120 BPM. Giữ độ nhún nếu đó là chủ ý."),
    "voices": ("Giữ bass và hát riêng bè trên trước khi đặt ba nốt mỗi ô.",
               "Nghe nối hai ô rồi kiểm khoảng di chuyển từng bè. Giữ nốt cọ nếu có chủ ý."),
    "hook": ("Giữ mức nghe và đổi duy nhất điểm vào của hợp âm cuối.",
             "Đảo thứ tự verse và chorus. Gõ lại mốc vào, đừng dùng độ lớn để chọn hook."),
    "dynamics": ("Giữ nguyên vị trí hi-hat. Nhấn một nốt mỗi phách bằng Velocity trong Graph Editor.",
                 "So hai bản đã cân mức. Nhắm mắt chỉ ra nốt nhấn rồi đối chiếu từng cột lực."),
}


def schedule(entries: list[Attempt]) -> list[int]:
    if not entries:
        return []
    first = entries[0].at
    return [first+d*DAY for d in (2,7) if not any(a.at>=first+d*DAY for a in entries[1:])]


def advice(book: PracticeBook13, now: int) -> Plan13 | None:
    if not book.saving or not book.personalize or book.skip_until>now:
        return None
    history = sorted((r for r in book.attempts if r.mode=="independent"
                      and r.confidence=="measured" and r.at<=now),key=lambda r:r.at)
    by_skill: dict[Skill,list[Attempt]]={}
    for r in history:
        by_skill.setdefault(r.kind,[]).append(r)
    overdue=min(((t,k) for k,entries in by_skill.items() for t in schedule(entries) if t<=now),
                default=None)
    skill = book.preference or (overdue[1] if overdue else history[-1].kind if history else "hats")
    selected = by_skill.get(skill,[])
    exercise, check = DRILLS[skill]
    due = schedule(selected)
    recurring = len(selected)>1 and selected[-1].finding==selected[-2].finding and all(
        r.code=="different" for r in selected[-2:])
    improving = (len(selected)>1 and selected[-1].finding==selected[-2].finding
                 and abs(selected[-1].value)<abs(selected[-2].value))
    if recurring and not improving:
        last=selected[-1]
        bar=last.finding[1]
        where=f"ô {bar}"
        if skill=="voices":
            voice=last.finding[-1]
            where+=f", bè {voice} tính từ thấp lên"
            exercise=f"Giữ bass, hát riêng bè {voice} rồi thử lại chỗ nối với hợp âm bên cạnh."
        elif skill=="hats":
            exercise="Gõ hai nhát mỗi phách, giữ lực đều."
            check="Ở 120 BPM, đối chiếu khoảng cách 240 tick trên lưới 480 tick mỗi phách."
            if bar=="4":
                exercise+=" Riêng phách cuối chia thành bốn nhát."
                check+=" Phách cuối cách nhau 120 tick."
            check+=" Solo hi-hat rồi nghe cùng click. Nếu độ nhún là chủ ý, giữ bản gốc để so."
        reason=f"Hai lượt tự làm khác mẫu ở {where}. Gần nhất {last.value} {last.unit}."
        exercise=f"Tập riêng ô {bar} trong 5 phút. "+exercise
    elif improving or len(selected)>1 and all(r.code=="match" for r in selected[-2:]):
        reason="Sai khác đã giảm hoặc hai lượt gần nhất khớp tiêu chí đo. Cần thử trên đoạn mới sau khoảng nghỉ."
        exercise="10 phút trong FL Studio. Dựng một đoạn mới ở 96 BPM, sau đó quay về 120 BPM cho bài nộp. "+exercise
    else:
        reason="Chưa đủ lượt tự làm lặp lại cùng dấu hiệu."
        exercise="Thử 5 phút, chưa xem mẫu. "+exercise
    if due and due[0]<=now:
        interval="48 giờ" if due[0]==selected[0].at+2*DAY else "7 ngày"
        reason=f"Đến hạn ôn sau {interval}. "+reason
    if book.preference:
        reason="Theo mục tiêu bạn tự chọn. "+reason
    return Plan13(skill=skill,reason=reason,exercise=exercise,check=check,due=due,independent=len(selected))


def measure(kind: Goal, left: bytes, right: bytes, revision: str, independent: bool,
            expressive: bool) -> Attempt:
    rev=sha256(kind.encode()+len(left).to_bytes(4,"big")+left+right).hexdigest()[:20]
    if revision!=rev:
        raise HTTPException(409,"Bản đo đã thay đổi. Hãy đo lại.")
    a,b=decode(left),decode(right) if right else None
    findings=compare(kind,a,b)
    key=lambda r: r.a if r.b is None else r.b
    row=max(findings,key=lambda r:abs(key(r)))
    # Ignore velocity, file metadata, note tails and unrelated channels when grading onsets.
    def digest(notes: tuple) -> str:
        events=sorted((n.tick,n.pitch) for n in notes if
            (n.channel==9 and n.pitch==42 if kind=="hats" else n.channel==0))
        return sha256(repr((kind,events)).encode()).hexdigest()[:32]
    fingerprint=digest(b or a)
    sample=any(fingerprint==digest(decode(s.midi())) for s in references(kind))
    mode="sample" if sample else "expressive" if expressive else "independent" if independent and not b else "guided"
    return Attempt(kind=kind,at=0,revision=rev,fingerprint=fingerprint,mode=mode,
        finding=row.id,value=key(row),unit=row.unit,review="new",confidence="measured",
        code="describe" if expressive else "different" if key(row) else "match")


def execute(library: Path, cmd: Command13, attempt: Attempt | None = None) -> View13:
    path=library.with_name(library.name+".practice13.sqlite3")
    now=int(time.time()*1000)
    book=PracticeBook13(owner=cmd.owner)
    if not path.exists() and cmd.action=="read" and attempt is None:
        return View13(book=book,plan=None)
    path.parent.mkdir(exist_ok=True,parents=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA secure_delete=ON")
        db.execute("BEGIN IMMEDIATE")
        schema=db.execute("PRAGMA user_version").fetchone()[0]
        if schema==0:
            db.execute("CREATE TABLE IF NOT EXISTS notebooks(owner TEXT PRIMARY KEY, data TEXT NOT NULL)")
            db.execute("PRAGMA user_version=1")
        elif schema!=1:
            raise HTTPException(409,"Phiên bản sổ chưa được hỗ trợ.")
        row=db.execute("SELECT data FROM notebooks WHERE owner=?",(cmd.owner,)).fetchone()
        if row:
            book=PracticeBook13.model_validate_json(row[0])
        if cmd.action=="read" and attempt is None:
            return View13(book=book,plan=advice(book,now))
        if not secrets.compare_digest(book.token,cmd.token) or book.owner!=cmd.owner:
            raise HTTPException(409,"Sổ đã đổi ở cửa sổ khác. Tải lại trước khi lưu.")
        if cmd.action=="erase":
            db.execute("DELETE FROM notebooks WHERE owner=?",(cmd.owner,))
            return View13(book=PracticeBook13(owner=cmd.owner),plan=None)
        if cmd.action=="start":
            book.saving=True
        elif cmd.action=="stop":
            book.saving=book.personalize=False
        elif cmd.action=="forget" and cmd.skill:
            book.attempts=[a for a in book.attempts if a.kind!=cmd.skill]
            if book.preference==cmd.skill:
                book.preference=None
        elif not book.saving:
            raise HTTPException(409,"Đang tắt lưu.")
        elif attempt:
            if any(r.fingerprint==attempt.fingerprint for r in book.attempts):
                return View13(book=book,plan=advice(book,now))
            if len(book.attempts)>=500:
                raise HTTPException(409,"Sổ đầy. Xuất bản sao và xóa bớt trước khi lưu.")
            prior=[r for r in book.attempts if r.mode=="independent" and r.kind==attempt.kind]
            attempt.at=now
            if attempt.mode=="independent" and prior:
                due=[d for d in schedule(prior) if now>=d]
                if due:
                    attempt.review="7d" if due[-1]==prior[0].at+7*DAY else "48h"
            book.attempts.append(attempt)
        elif cmd.action=="choose":
            book.preference=cmd.skill
        elif cmd.action in ("suggest","pause","skip"):
            book.personalize=cmd.action!="pause"
            book.skip_until=now+DAY if cmd.action=="skip" else 0
        elif cmd.action=="restore" and cmd.backup and cmd.backup.owner==cmd.owner:
            known={r.fingerprint for r in book.attempts}
            for item in cmd.backup.attempts:
                if item.fingerprint not in known:
                    book.attempts.append(item.model_copy(update=dict(mode="imported",confidence="unverified",review="new")))
                    known.add(item.fingerprint)
            if len(book.attempts)>500:
                raise HTTPException(409,"Bản ghép vượt giới hạn sổ.")
            if not book.preference:
                book.preference=cmd.backup.preference
        else:
            raise HTTPException(422,"Kiểm tra hồ sơ và nội dung cần lưu.")
        book.token=secrets.token_hex(16)
        db.execute("INSERT OR REPLACE INTO notebooks VALUES(?,?)",(book.owner,book.model_dump_json()))
        return View13(book=book,plan=advice(book,now))


@router.post("")
def update(cmd: Command13, request: Request) -> View13:
    return execute(request.app.state.practice_library,cmd)


@router.post("/{kind}")
async def record(request: Request, kind: Goal,size: int,revision: str,
                 independent: bool=False,expressive: bool=False) -> View13:
    body=await request.body()
    if not 0<size<=len(body) or max(size,len(body)-size)>524288:
        raise HTTPException(422,"Kiểm tra kích thước MIDI.")
    try:
        cmd=Command13(owner=request.headers.get("x-owner",""),token=request.headers.get("x-version",""),action="read")
        entry=await run_in_threadpool(measure,kind,body[:size],body[size:],revision,independent,expressive)
    except ValueError as exc:
        raise HTTPException(422,"Kiểm tra hồ sơ và MIDI.") from exc
    return await run_in_threadpool(execute,request.app.state.practice_library,cmd,entry)
