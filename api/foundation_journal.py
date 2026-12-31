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
from .foundation_drills import DrillAnswer, DrillFeedback, LESSON, Skill, grade, interval


@dataclass(frozen=True)
class Policy:
    distinct: int = 2
    first: int = 48*3600
    later: int = 7*86400


class JournalWrite(Notebook):
    operation: str = Field(pattern=r"^[a-f0-9-]{36}$")
    answer: DrillAnswer
    action: Literal["check","hint","postpone"]


class JournalEvent(Model):
    request: JournalWrite
    lesson: str
    version: Literal[1]
    attempt: int
    at: int
    feedback: DrillFeedback


class ReviewPlan(Model):
    skill: Skill
    stage: str
    due: int
    round: int
    seed: int
    last: JournalEvent | None
    recent: list[JournalEvent]


PERIOD = dict(ear=16, grid=20, interval=42, scale=14, chord=21, repair=21)


def identity(skill: Skill, seed: int) -> tuple[int, ...]:
    # Two entries in the interval rotation teach the same ascending major third.
    if skill == "interval":
        return interval(seed)[:2]
    return (seed % PERIOD[skill],)


def plan(skill: Skill, events: list[JournalEvent], policy: Policy = Policy()) -> ReviewPlan:
    due = level = 0
    success: set[tuple[int, ...]] = set()
    seen: set[tuple[int, ...]] = set()
    assisted = {identity(skill, 0)}
    used_keys: set[int] = set()
    recent: list[JournalEvent] = []
    state = "Chưa kiểm"
    last = None
    seed = 1
    for e in events:
        a = e.request.answer
        if a.skill!=skill:
            continue
        if e.request.action=="postpone":
            if due and e.at>=due:
                due = e.at+86400
            continue
        last = e
        recent.append(e)
        key = identity(skill,a.seed)
        seed = max(seed, a.seed+1)
        if a.hint or a.seed==0 or e.request.action=="hint":
            assisted.add(key)
        if e.request.action=="hint":
            state = "Đã xem gợi ý"
            continue
        if e.feedback.code=="unheard":
            continue
        if e.feedback.code=="application":
            state="Đúng phần kỹ thuật · cần vận dụng trên bản đệm"
            continue
        if e.feedback.code!="ok":
            state = "Cần sửa · "+e.feedback.detail
            assisted.add(key)
            success.clear()
            used_keys.clear()
            due = level = 0
            continue
        if key in assisted:
            state = "Đã sửa / có trợ giúp · thử đề mới"
            continue
        if key in seen:
            continue
        if skill=="chord" and due and level==1 and a.seed%7 in used_keys:
            state="Hãy chuyển sang một giọng khác để ôn"
            continue
        if not level:
            used_keys.add(a.seed%7)
        seen.add(key)
        success.add(key)
        if due and e.at>=due:
            level+=1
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
    # Stay within the request bounds even after opening a bookmarked high seed.
    # One full rotation suffices. Replaying an exhausted set is practice only.
    if seed + PERIOD[skill] > 1_000_000:
        seed = 1
    for candidate in range(seed, seed + PERIOD[skill]):
        if skill == "chord" and level == 1 and candidate % 7 in used_keys:
            continue
        key = identity(skill, candidate)
        if key not in seen and key not in assisted:
            seed = candidate
            break
    else:
        state += " · Đã hết đề mới, lượt lặp chỉ để luyện"
    return ReviewPlan(skill=skill,stage=state,due=due,round=level,seed=seed,last=last,recent=recent[-10:])


def inspect_journal(db: sqlite3.Connection) -> int:
    total=0
    for profile,operation,body in db.execute("SELECT profile,operation,body FROM foundation_log"):
        event=JournalEvent.model_validate_json(body)
        item=event.request
        if (item.profile,item.operation,LESSON[item.answer.skill])!=(profile,operation,event.lesson):
            raise ValueError("Inconsistent practice journal")
        total+=1
    return total


def journal(path: Path, item: Notebook, now: int | None=None) -> list[ReviewPlan]:
    side=path.with_name(path.name+".songs.sqlite3")
    events: list[JournalEvent]=[]
    writing=isinstance(item,JournalWrite)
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
                old=next((e for e in events if e.request.operation==item.operation),None)
                if old and old.request!=item:
                    raise Conflict()
                prior=[e for e in events if e.request.answer.skill==a.skill and e.request.answer.seed==a.seed]
                dup=prior and prior[-1].request.answer==a and prior[-1].request.action==item.action
                if not old and (not dup or item.action=="postpone"):
                    at=int(time.time()) if now is None else now
                    if item.action=="postpone":
                        due=plan(a.skill,events).due
                        if not due or at<due:
                            return [plan(k,events) for k in LESSON]
                    result=grade(a) if item.action=="check" else DrillFeedback(code=item.action,detail="")
                    if a.skill=="chord" and result.code=="ok" and not a.application_bar:
                        current=plan(a.skill,events)
                        if current.round==2 and at>=current.due:
                            result=DrillFeedback(code="application",detail="Đúng phần dựng. Hãy tự thử nối hai hợp âm trên bản đệm và ghi ô đã dùng.")
                    count=sum(e.request.action=="check" for e in prior)
                    event=JournalEvent(request=item,at=at,attempt=count+int(item.action=="check"),
                                       lesson=LESSON[a.skill],version=1,feedback=result)
                    db.execute("INSERT INTO foundation_log VALUES(?,?,?)",
                               (item.profile,item.operation,event.model_dump_json()))
                    events.append(event)
    return [plan(k,events) for k in LESSON]


def journal_router(path: Path) -> APIRouter:
    router=APIRouter(prefix="/foundation")

    @router.post("/reviews")
    def read(item: Notebook) -> list[ReviewPlan]:
        return journal(path,item)

    @router.put("/record")
    def record(item: JournalWrite) -> list[ReviewPlan]:
        return journal(path,item)

    return router
