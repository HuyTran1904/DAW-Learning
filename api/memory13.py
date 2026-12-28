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
Skill = Literal["hats","voices","hook","dynamics","timing","kickbass","balance","structure"]
DAY = 86_400_000


class Attempt(Model):
    kind: Skill
    at: int = Field(ge=0,le=8640000000000000)
    revision: str = Field(pattern="^[a-f0-9]{20}$")
    fingerprint: str = Field(pattern="^[a-f0-9]{32}$")
    mode: Literal["guided","independent","sample","imported","expressive"]
    finding: str = Field(pattern="^(b[1-4]-(v[123]|grid|entry|accent|contact|mono|density)|studio-(manual|midi|wav))$")
    value: float = Field(ge=-131072,le=131072)
    unit: Literal["bán âm","nhát lệch, thiếu hoặc thừa","tick","velocity","nhát","%","nốt","lượt tự khai"]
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
    missed: list[int]
    transfer: bool


class View13(Model):
    book: PracticeBook13
    plan: Plan13 | None


class Command13(Model):
    owner: str = Field(pattern="^[a-f0-9]{64}$")
    token: str = Field(default="",pattern="^(?:[a-f0-9]{32})?$")
    practice: Literal["manual","wav","midi"] | None = None
    nonce: str = Field(default="",pattern="^(?:[a-f0-9]{32})?$")
    action: Literal["reflect","read","start","stop","suggest","pause","skip","choose","forget","erase","restore"]
    skill: Skill | None = None
    backup: Archive | None = None


DRILLS = {
    "timing": ("MIDI 4/4, kênh 1. Đặt tám đầu nốt đơn cách nhau nửa phách từ tick 0 ở ô 1.",
               "Solo với click. Bài lưới thẳng cho lệch tối đa 1/96 nốt đen. Không áp dụng cho swing."),
    "kickbass": ("MIDI 4/4, ô 1. Đặt ít nhất hai kick nốt 36 kênh 10 và bass kênh 2. Thử cho đầu bass trùng từng kick.",
                 "Đếm kick thiếu đầu bass cùng tick. Nghe riêng rồi nghe chung. Lùi lại nếu mất độ nảy."),
    "balance": ("WAV stereo 0,5–30 giây. Thử giữ RMS mono từ 80% RMS stereo trở lên trong bài này.",
                "Đảo mono và stereo ở mức nghe vừa. Nếu giọng mỏng đi, thử giảm độ rộng trên một lớp, không kết luận nguyên nhân từ RMS."),
    "structure": ("MIDI 4/4, kênh 1. Đặt ít nhất hai nốt ở mỗi ô 1 và 2. Thử cho ô 2 nhiều đầu nốt hơn ô 1.",
                  "So số đầu nốt ô 2 trừ ô 1 rồi nghe chuyển đoạn. Nếu câu hát mất chỗ thở, quay lại."),

    "hats": ("Gõ hai nhát mỗi phách ở ba ô đầu. Riêng phách cuối ô 4, chia thành bốn nhát. Giữ lực đều.",
             "Solo hi-hat, so đầu nốt ở 120 BPM. Giữ độ nhún nếu đó là chủ ý."),
    "voices": ("Giữ bass và hát riêng bè trên trước khi đặt ba nốt mỗi ô.",
               "Nghe nối hai ô rồi kiểm khoảng di chuyển từng bè. Giữ nốt cọ nếu có chủ ý."),
    "hook": ("Giữ mức nghe và đổi duy nhất điểm vào của hợp âm cuối.",
             "Đảo thứ tự verse và chorus. Gõ lại mốc vào, đừng dùng độ lớn để chọn hook."),
    "dynamics": ("Ô 1 MIDI 4/4, tám hi-hat nốt 42 kênh 10 đều nửa phách từ tick 0. Trong Graph Editor, tăng Velocity từng nhát đầu phách cao hơn nhát kế ít nhất 10.",
                 "So hai bản đã cân mức. Nhắm mắt chỉ ra nốt nhấn rồi đối chiếu từng cột lực."),
}


def schedule(entries: list[Attempt], now: int | None = None) -> list[int]:
    if not entries:
        return []
    first = entries[0].at
    now = entries[-1].at if now is None else now
    completed = {a.review for a in entries[1:]}
    return [first+d*DAY for d, label in ((2,"48h"),(7,"7d"))
            if label not in completed and (d==7 or now<first+7*DAY)]


def advice(book: PracticeBook13, now: int) -> Plan13 | None:
    if not book.saving or not book.personalize or book.skip_until>now:
        return None
    history = sorted((r for r in book.attempts if r.mode=="independent"
                      and r.confidence=="measured" and r.at<=now),key=lambda r:r.at)
    by_skill: dict[Skill,list[Attempt]]={}
    for r in history:
        by_skill.setdefault(r.kind,[]).append(r)
    overdue=min(((t,k) for k,entries in by_skill.items() for t in schedule(entries,now) if t<=now),
                default=None)
    skill = book.preference or (overdue[1] if overdue else history[-1].kind if history else "hats")
    selected = by_skill.get(skill,[])
    exercise, check = DRILLS[skill]
    due = schedule(selected,now)
    missed = ([selected[0].at+2*DAY] if selected and now>=selected[0].at+7*DAY and
              all(r.review!="48h" for r in selected) else [])
    matches = [r for r in selected if r.code=="match"]
    transfer = any(r.review!="new" and len({p.fingerprint for p in matches
                   if p.at<r.at and p.fingerprint!=r.fingerprint})>=2 for r in matches)
    recurring = len(selected)>1 and selected[-1].finding==selected[-2].finding and all(
        r.code=="different" for r in selected[-2:])
    improving = (skill in ("voices","hats","hook","timing") and len(selected)>1 and selected[-1].finding==selected[-2].finding
                 and abs(selected[-1].value)<abs(selected[-2].value))
    if recurring and not improving:
        last=selected[-1]
        bar=last.finding[1]
        where="đoạn stereo" if skill=="balance" else f"ô {bar}"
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
        exercise=f"Tập riêng {where} trong 5 phút. "+exercise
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
    return Plan13(skill=skill,reason=reason,exercise=exercise,check=check,due=due,independent=len(selected),
                  missed=missed,transfer=transfer)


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
    if cmd.action=="reflect":
        if (cmd.skill not in ("hook","voices","dynamics") or not cmd.nonce or not cmd.practice or
                cmd.practice!="manual" and (cmd.skill=="dynamics")!=(cmd.practice=="midi")):
            raise HTTPException(422,"Kiểm tra bài và cách thực hành.")
        ref=sha256((cmd.owner+cmd.skill+cmd.nonce).encode()).hexdigest()
        attempt=Attempt(kind=cmd.skill,at=0,revision=ref[:20],fingerprint=ref[:32],mode="guided",
                        finding="studio-"+cmd.practice,value=1,unit="lượt tự khai",review="new",
                        confidence="unverified",code="describe")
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
            db.execute("PRAGMA user_version=2")
        elif schema not in (1,2):
            raise HTTPException(409,"Phiên bản sổ chưa được hỗ trợ.")
        row=db.execute("SELECT data FROM notebooks WHERE owner=?",(cmd.owner,)).fetchone()
        if row:
            book=PracticeBook13.model_validate_json(row[0])
        if cmd.action=="read" and attempt is None:
            return View13(book=book,plan=advice(book,now))
        if not secrets.compare_digest(book.token,cmd.token) or book.owner!=cmd.owner:
            raise HTTPException(409,"Sổ đã đổi ở cửa sổ khác. Tải lại trước khi lưu.")
        # Preserve an exact v1 snapshot under the same write lock. DDL and copy
        # roll back together, including when the requested operation fails.
        backup=library.with_name(library.name+".before14.practice13.sqlite3")
        if schema==1 or (cmd.action in ("erase","forget") and backup.exists()):
            db.execute("ATTACH DATABASE ? AS old",(str(backup),))
            if schema==1:
                existing=db.execute("SELECT name FROM old.sqlite_master WHERE type='table'").fetchall()
                if existing:
                    raise HTTPException(409,"Đã có bản sao trước nâng cấp. Giữ riêng bản sao trước khi tiếp tục.")
                db.execute("CREATE TABLE old.notebooks(owner TEXT PRIMARY KEY, data TEXT NOT NULL)")
                db.execute("INSERT INTO old.notebooks SELECT * FROM main.notebooks")
                db.execute("PRAGMA old.user_version=1")
                db.execute("PRAGMA main.user_version=2")
            if cmd.action in ("erase","forget"):
                db.execute("DELETE FROM old.notebooks WHERE owner=?",(cmd.owner,))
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
            if cmd.action=="reflect":
                prior=[r for r in book.attempts if r.finding.startswith("studio-") and r.kind==attempt.kind
                       and r.mode=="guided"]
            if (attempt.mode=="independent" or cmd.action=="reflect") and prior:
                due=[d for d in schedule(prior,now) if now>=d]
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


Extra = Literal["timing","dynamics","kickbass","balance","structure"]


def drill(kind: Extra, raw: bytes, solo: bool) -> Attempt:
    """Fixed exercises, no claim about quality outside the named criterion."""
    from coach.inspection14 import describe, read_wave, revision, rms, timeline
    if kind=="balance":
        report=read_wave(raw,"wav")
        r=describe(report)
        if r["channels"]!=2:
            raise ValueError("Cần WAV stereo.")
        ratio=r["mono"]/r["rms"]
        finding,value,unit,match="b1-mono",round(100*ratio,4),"%",ratio>=.8
        # Discard filename, header, gain and polarity. Summarize 32 temporal windows.
        import numpy as np
        x=report.samples
        signature=[(round(rms(w)/r["rms"],3),round(rms(w.mean(axis=1))/r["rms"],3))
                   for w in np.array_split(x,32)]
    else:
        data=timeline(raw)
        if any((n,d)!=(4,4) for _,n,d in data["meter"]):
            raise ValueError("Bài này dùng 4/4.")
        ppq=data["ppq"]
        ns=data["notes"]
        if kind=="kickbass":
            kicks=[n["tick"] for n in ns if n["bar"]==1 and n["channel"]==10 and n["pitch"]==36]
            bass={n["tick"] for n in ns if n["bar"]==1 and n["channel"]==2}
            if len(set(kicks))<2 or not bass:
                raise ValueError(DRILLS[kind][0])
            signature=[sorted({t/ppq for t in seq}) for seq in (kicks,bass)]
            missing=len(set(kicks)-bass)
            finding,value,unit,match="b1-contact",missing,"nhát",not missing
        elif kind=="structure":
            bars=[[n["tick"]/ppq for n in ns if n["bar"]==k and n["channel"]==1] for k in (1,2)]
            if min(map(len,bars))<2:
                raise ValueError(DRILLS[kind][0])
            signature=bars
            diff=len(bars[1])-len(bars[0])
            finding,value,unit,match="b2-density",diff,"nốt",diff>0
        else:
            row=[n for n in ns if n["bar"]==1 and (n["channel"]==1 if kind=="timing" else
                 n["channel"]==10 and n["pitch"]==42)]
            if len({n["tick"] for n in row})!=8 or len(row)!=8:
                raise ValueError(DRILLS[kind][0])
            signature=[n["tick"]/ppq for n in row]
            if kind=="timing":
                worst=max(abs(n["tick"]-i*ppq/2) for i,n in enumerate(row))
                finding,value,unit,match="b1-grid",worst,"tick",worst<=ppq/96
            else:
                velocity=[n["velocity"] for n in row]
                if any(abs(t-i/2)>1/96 for i,t in enumerate(signature)):
                    raise ValueError(DRILLS[kind][0])
                signature=velocity
                accent=min(velocity[i]-velocity[i+1] for i in range(0,8,2))
                finding,value,unit,match="b1-accent",accent,"velocity",accent>=10
    fingerprint=sha256(repr((kind,signature)).encode()).hexdigest()[:32]
    return Attempt(kind=kind,at=0,revision=revision(raw)[:20],fingerprint=fingerprint,
                   mode="independent" if solo else "guided",finding=finding,value=value,
                   unit=unit,review="new",confidence="measured",code="match" if match else "different")


@router.post("/drill/{kind}")
async def save_drill(request: Request, kind: Extra, solo: bool=False) -> View13:
    cmd=Command13(owner=request.headers.get("x-owner",""),token=request.headers.get("x-version",""),action="read")
    item=await run_in_threadpool(drill,kind,await request.body(),solo)
    return await run_in_threadpool(execute,request.app.state.practice_library,cmd,item)
