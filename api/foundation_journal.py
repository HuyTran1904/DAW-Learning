"""Append-only notebook sidecar. Practice clocks are scoped to profile and skill."""
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
import sqlite3
import time
from typing import Literal

from fastapi import APIRouter
from pydantic import Field

from .classroom import Conflict, Model
from .song38 import Notebook
from .foundation_drills import (DrillAnswer, DrillFeedback, LESSON, Skill, grade, interval, grid,
                                rests, target, COUNTS, BASIC, written, chord_goal, TONICS, repair, task)


@dataclass(frozen=True)
class Policy:
    distinct: int = 2
    first: int = 48*3600
    later: int = 7*86400
    retry: int = 86400


class JournalWrite(Notebook):
    operation: str = Field(pattern=r"^[a-f0-9-]{36}$")
    answer: DrillAnswer
    mode: Literal["practice","exam","example"] = "practice"
    action: Literal["check","hint","postpone","view"]


class JournalEvent(Model):
    request: JournalWrite
    lesson: str
    version: Literal[1, 2, 3]
    attempt: int
    at: int
    feedback: DrillFeedback


class ReviewPlan(Model):
    recurring: str = ""
    correction: str = ""
    challenge: int = 0
    formulas: int
    recognized: int
    legacy_scale: bool
    retry: bool
    viewed: bool
    independent: int
    helped: bool
    verified: int
    skill: Skill
    stage: str
    due: int
    round: int
    seed: int
    last: JournalEvent | None
    recent: list[JournalEvent]
    ready: bool
    confirmation: bool
    assisted: bool
    exhausted: bool
    current: JournalEvent | None


PERIOD = dict(ear=16, grid=20, interval=42, scale=14, chord=21, repair=21)


def identity(skill: Skill, seed: int) -> tuple[int, ...]:
    if skill=="ear" and 4000<=seed<4140:
        section,j=divmod(seed-4000,14)
        return (-2, section, (j+j//2+section)%2 if section==5 else j)
    if 3000<=seed<4000:
        return (-1,(seed-3000)%BASIC[skill])
    if 2000<=seed<3000:
        if skill=="chord":
            return (TONICS[seed%7],*chord_goal(seed))
        if skill=="scale":
            return (TONICS[seed%7],seed%2)
        if skill=="repair":
            ns,i=repair(seed)
            return (*ns,i)
    if skill=="scale":
        return (-3,seed%2)
    # Two entries in the interval rotation teach the same ascending major third.
    if skill == "ear":
        return (*target(seed), *rests(seed))
    if skill == "grid":
        return tuple(grid(seed))
    if skill == "interval":
        return (*interval(seed)[:2],*map(ord,written(seed)))
    if skill == "chord":
        return (TONICS[seed%7],0,1,(1,0,2)[seed%3],True)
    return (seed % PERIOD[skill],)


def plan(skill: Skill, events: list[JournalEvent], policy: Policy = Policy(), *, now: int | None = None,
         selected: int = 1, project: str = "") -> ReviewPlan:
    clock = int(time.time()) if now is None else now
    due = level = 0
    current = None
    viewed = False
    confirm = False
    verified = 0
    success: set[tuple[int, ...]] = set()
    seen: set[tuple[int, ...]] = set()
    previewed: set[tuple[int, ...]] = set()
    assisted = set() if skill=='scale' else {identity(skill, 0)}
    used_keys: set[int] = set()
    formulas: set[int] = set()
    legacy_scale = retry = False
    recent: list[JournalEvent] = []
    state = "Chưa kiểm"
    last = None
    seed = 1
    for e in events:
        a = e.request.answer
        if a.skill!=skill:
            continue
        viewed=True
        if e.request.action=="view":
            previewed.add(identity(skill,a.seed))
            continue
        if e.request.action=="postpone":
            if due and e.at>=due:
                due = e.at+86400
            continue
        if a.seed == selected and e.request.project == project and (e.version>=2 or a.seed<2000):
            current = e
        last = e
        recent.append(e)
        key = identity(skill, a.seed%PERIOD[skill] if e.version==1 and a.seed>=2000 else a.seed)
        if skill=="scale" and key[0]==-3 and e.version<3:
            # Replay the old clock without crediting those answers as keyboard work.
            legacy_scale=True
            if a.seed%14:
                key=(-4,a.seed%14)
        seed = max(seed, a.seed+1)
        if a.hint or a.seed==0 or e.request.mode=="example" or e.request.action=="hint":
            assisted.add(key)
        if e.request.action=="hint":
            if not level and not success:
                state = "Đã xem gợi ý"
            continue
        if e.feedback.code=="unheard":
            continue
        if skill=="scale" and key[0]==-3:
            if e.feedback.code=="ok" and key not in assisted and a.seed:
                formulas.add(a.seed%2)
                if not level:
                    state="Nhớ công thức · cần dựng trên phím"
            elif e.feedback.code!="ok":
                assisted.add(key)
            continue
        if 3000<=a.seed<4140 and e.version!=1:
            if not level and not success:
                state="Đã nhận biết · thử tự dựng" if e.feedback.code=="ok" else "Nghe lại mốc rồi thử đề khác"
            if e.feedback.code!="ok":
                assisted.add(key)
            else:
                seen.add(key)
            continue
        if e.feedback.code=="application":
            state="Đúng phần kỹ thuật · cần vận dụng trên bản đệm"
            continue
        if e.feedback.code!="ok":
            state = "Cần sửa · "+e.feedback.detail
            official = (due and e.at>=due and e.request.mode=="exam"
                        and key not in assisted and key not in seen and not a.hint)
            assisted.add(key)
            if e.version<3:
                success.clear()
                used_keys.clear()
                due = level = 0
            elif official:
                retry=True
                due=e.at+policy.retry
                state="Cần củng cố · "+e.feedback.detail
            continue
        if key in assisted:
            if not level:
                state = "Đã sửa / có trợ giúp · thử đề mới"
            continue
        if key in seen:
            continue
        if skill == "grid":
            confirm = e.version == 1
        if skill=="chord" and due and level==1 and a.seed%7 in used_keys:
            state="Hãy chuyển sang một giọng khác để ôn"
            continue
        if not level:
            used_keys.add(a.seed%7)
        seen.add(key)
        success.add(key)
        if due and e.at>=due:
            retry=False
            level+=1
            verified=max(verified,level)
            due = e.at+policy.later if level==2 else 0
            state = "Đã kiểm lại sau 48 giờ" if level==2 else "Đã kiểm lại sau 7 ngày"
            if level==3 and skill=="chord":
                state+=" · vận dụng tự khai"
        elif not level:
            state = "Tự làm đúng một đề"
            if len(success)>=policy.distinct:
                level=1
                due=e.at+policy.first
                state="Đúng độc lập ở hai đề khác nhau"
    ready = bool(due and clock >= due)
    # Rotate over unseen content. Keep two variations for later reviews.
    start = seed if seed < 1000 else 1
    candidates = list(range(start, start + PERIOD[skill]))
    if skill in ("grid", "ear"):
        if all(identity(skill, n) in assisted | seen for n in candidates):
            state += " · Đã hết đề mới trong bộ cũ, chuyển sang mẫu có khoảng nghỉ"
        candidates.extend(range(1000, 1192 if skill=="ear" else 1128))
    if skill=="scale" and (ready or selected<3000 or selected>=4000):
        candidates=list(range(2000,2000+COUNTS[skill]))
    elif not ready and skill=="ear" and 4000<=selected<4140:
        start=4000+(selected-4000)//14*14
        candidates=list(range(selected+1,start+14))+list(range(start,selected))
    elif not ready and 3000<=selected<4000:
        candidates=list(range(3000,3000+BASIC[skill]))
    elif 2000<=selected<3000:
        candidates=list(range(2000,2000+COUNTS[skill]))+candidates
    else:
        candidates.extend(range(2000,2000+COUNTS[skill]))
    available = []
    # A preview affects rotation only. It is neither help nor a scored attempt.
    excluded = seen | assisted | previewed | {identity(skill,selected)}
    for candidate in candidates:
        if skill == "chord" and level == 1 and candidate % 7 in used_keys:
            continue
        key = identity(skill, candidate)
        if key not in excluded:
            excluded.add(key)
            available.append(candidate)
    reserve = (3-level) if due and not ready and not 3000<=selected<4140 else 0
    exhausted = len(available) <= reserve
    if exhausted:
        state += " · " + ("Đang giữ đề mới cho lần ôn" if available else "Hết đề độc lập, hãy thử vận dụng")
    seed = available[0] if not exhausted else 1
    errors: dict[str,set[tuple[int,...]]] = {}
    messages: dict[str,str] = {}
    for event in recent[-16:]:
        answer=event.request.answer
        if (event.request.action!="check" or answer.listening!="heard" or not answer.seed
                or event.request.mode=="example" or answer.hint):
            continue
        code=event.feedback.code
        if code in {"ok","application","missing","unheard"}:
            continue
        errors.setdefault(code,set()).add(identity(skill,answer.seed))
        messages[code]=event.feedback.detail.split(" Đáp án")[0][:144]
    recurring=next((k for k in reversed(errors) if len(errors[k])>=2),"")
    attempted=seen | assisted | previewed | {identity(skill,e.request.answer.seed) for e in recent}
    fresh=[n for n in range(2000,2000+COUNTS[skill]) if identity(skill,n) not in attempted
           and (skill!="chord" or (chord_goal(n)[2] and chord_goal(n)[3]))]
    challenge=fresh[0] if len(fresh)>reserve else 0
    return ReviewPlan(recurring=recurring,correction=messages.get(recurring,""),challenge=challenge,formulas=len(formulas), recognized=sum(k[0]==-1 for k in seen),
                      legacy_scale=legacy_scale, retry=retry,skill=skill,stage=state,due=due,round=level,seed=seed,last=last,recent=recent[-10:],
                      ready=ready, confirmation=confirm, assisted=identity(skill, selected) in assisted,viewed=viewed,
                      current=current, exhausted=exhausted,
                      independent=sum(key[0]>=0 for key in seen),helped=bool(len(assisted)>(0 if skill=="scale" else 1) or any(e.request.answer.hint for e in recent)),verified=verified)


def inspect_journal(db: sqlite3.Connection) -> int:
    total=0
    for profile,operation,body in db.execute("SELECT profile,operation,body FROM foundation_log"):
        event=JournalEvent.model_validate_json(body)
        item=event.request
        expected=task(item.answer).lesson if event.version>=2 else LESSON[item.answer.skill]
        if (item.profile,item.operation,expected)!=(profile,operation,event.lesson):
            raise ValueError("Inconsistent practice journal")
        total+=1
    return total


def journal(path: Path, item: Notebook, now: int | None=None, selected: int = 1) -> list[ReviewPlan]:
    side=path.with_name(path.name+".songs.sqlite3")
    events: list[JournalEvent]=[]
    writing=isinstance(item,JournalWrite)
    def plans() -> list[ReviewPlan]:
        return [plan(k, events, now=now, selected=selected, project=item.project) for k in LESSON]
    if side.exists() or writing:
        with closing(sqlite3.connect(side,timeout=3)) as db,db:
            db.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
            if writing:
                db.execute("""CREATE TABLE IF NOT EXISTS foundation_log(
                    profile TEXT NOT NULL, operation TEXT NOT NULL, body TEXT NOT NULL,
                    PRIMARY KEY(profile,operation))""")
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='foundation_log'").fetchone():
                events=[JournalEvent.model_validate_json(r[0]) for r in db.execute(
                    "SELECT body FROM foundation_log WHERE profile=? ORDER BY rowid",(item.profile,))]
            if isinstance(item,JournalWrite):
                a=item.answer
                selected=a.seed
                old=next((e for e in events if e.request.operation==item.operation),None)
                if old and old.request!=item:
                    raise Conflict()
                if item.action=="view" and any(
                    e.request.project==item.project and e.request.answer.skill==a.skill
                    and identity(a.skill,e.request.answer.seed)==identity(a.skill,a.seed) for e in events
                ):
                    return plans()
                prior=[e for e in events if e.request.answer.skill==a.skill and e.request.answer.seed==a.seed
                       and e.request.project==item.project and e.request.action!="view"]
                dup=prior and prior[-1].request.answer==a and prior[-1].request.action==item.action
                if not old and (not dup or item.action=="postpone"):
                    at=int(time.time()) if now is None else now
                    if item.action=="postpone":
                        due=plan(a.skill,events).due
                        if not due or at<due:
                            return plans()
                    result=grade(a) if item.action=="check" else DrillFeedback(code=item.action,detail="")
                    if a.skill=="chord" and result.code=="ok" and not a.application_bar and not 3000<=a.seed<4000:
                        current=plan(a.skill,events)
                        if current.round==2 and at>=current.due:
                            result=DrillFeedback(code="application",detail="Đúng phần dựng. Hãy tự thử nối hai hợp âm trên bản đệm và ghi ô đã dùng.")
                    count=sum(e.request.action=="check" for e in prior)
                    event=JournalEvent(request=item,at=at,attempt=count+int(item.action=="check"),
                                       lesson=task(a).lesson,version=3,feedback=result)
                    db.execute("INSERT INTO foundation_log VALUES(?,?,?)",
                               (item.profile,item.operation,event.model_dump_json()))
                    events.append(event)
    return plans()


def journal_router(path: Path) -> APIRouter:
    router=APIRouter(prefix="/foundation")

    @router.post("/reviews")
    def read(item: Notebook, seed: int = 1) -> list[ReviewPlan]:
        return journal(path,item,selected=seed)

    @router.put("/record")
    def record(item: JournalWrite) -> list[ReviewPlan]:
        return journal(path,item)

    return router
