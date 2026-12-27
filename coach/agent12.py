"""Read-only, bounded evidence policy. No model, user-controlled tools or transcript."""
from __future__ import annotations

from dataclasses import dataclass,field
import os
from pathlib import Path
import re
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as WaitTimeout
from contextvars import copy_context
from threading import BoundedSemaphore
from . import fit13
from typing import Callable,Literal

from pydantic import BaseModel,ConfigDict,Field
from . import graph12 as g, hybrid, knowledge as kb
from .evidence12 import MetricPair
from .intent import fold

POOL=ThreadPoolExecutor(max_workers=2,thread_name_prefix="pc-reader")
SLOTS=BoundedSemaphore(2)
MAX_TOOLS=6
MAX_REPLANS=2
DEADLINE=4.0


class Step(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    goal: Literal["knowledge","procedure","review","comparison"]
    tool: Literal["chapter","graph","refine","verify","finding"]
    ids: list[str] = Field(max_length=6)
    result: Literal["matched","partial","empty","conflict","invalid"]
    covered: int
    total: int
    ms: int
    next: Literal["expand","verify","lookup","finish","ask","stop"]
    reason: str=""
    tasks: list[str]=Field(default_factory=list,max_length=6)
    skipped: list[str]=Field(default_factory=list,max_length=1)
    object_code: str="other"


@dataclass
class Turn:
    result: g.Result
    goal: str
    revision: str
    daw: str
    missing: set[str]
    trace: list[Step]=field(default_factory=list)
    replans: int=0
    conflict: bool=False
    stop: str=""
    measure: str=""
    budget: int=MAX_TOOLS
    deadline: float=0
    seen: set[tuple]=field(default_factory=set)


def on() -> bool:
    return os.getenv("DAW_AGENT12")=="1"


def resolve(question: str, root: Path, *,graph: bool,daw: str="FL Studio",
            revision: str="", finding: MetricPair|None=None,
            current: Callable[[],str]|None=None, cancelled: Callable[[],bool]|None=None,
            timeout: float=DEADLINE) -> Turn:
    started=time.perf_counter()
    names=g.topics(question,daw)
    brief=fit13.plan(question,names,daw)
    rejected=[]
    goal="procedure" if re.search(r"\b(cach|lam|dung|chinh|dat|thu)\b",fold(question)) else "knowledge"
    if finding:
        goal="comparison" if finding.b is not None else "review"
    required={g.ROUTES[n].sid for n in names}
    empty=g.Result("","",names,[],[],[],{})
    turn=Turn(empty,goal,revision,daw,required.copy(),deadline=started+min(timeout,DEADLINE))
    if not names:
        turn.stop="scope"
        return turn
    generation=""
    key=""
    start=time.perf_counter()

    def guard() -> None:
        if cancelled and cancelled():
            raise InterruptedError
        if time.perf_counter()>turn.deadline:
            raise TimeoutError
        if (current and current()!=revision or generation and generation!=kb.active(root)
                or key and g.active(root)!=key):
            raise ValueError("stale")
        if set(kb.revoked(root)) & required:
            raise PermissionError

    def bounded(fn: Callable, *args, **kwargs):
        if not SLOTS.acquire(False):
            raise TimeoutError
        try:
            future=POOL.submit(copy_context().run,fn,*args,**kwargs)
        except Exception:
            SLOTS.release()
            raise
        future.add_done_callback(lambda _:SLOTS.release())
        while True:
            remaining=turn.deadline-time.perf_counter()
            if remaining<=0:
                raise TimeoutError
            if cancelled and cancelled():
                raise InterruptedError
            try:
                return future.result(timeout=min(remaining,.05))
            except WaitTimeout:
                if future.done():
                    return future.result()

    def begin(tool: str,*args: str) -> None:
        nonlocal start
        guard()
        if turn.budget<=0 or (tool,args) in turn.seen:
            raise ValueError("loop")
        turn.seen.add((tool,args))
        turn.budget-=1
        start=time.perf_counter()

    def record(tool: str, ids: list[str], action: str, reason: str="") -> None:
        guard()
        turn.trace.append(Step(goal=goal,tool=tool,ids=ids,tasks=list(names),
            object_code=brief.instrument,skipped=rejected if tool=="chapter" else [],
            result="conflict" if turn.conflict and tool=="chapter" else
                   "empty" if not ids else "partial" if turn.missing else "matched",
            covered=len(required)-len(turn.missing),total=len(required),
            ms=round((time.perf_counter()-start)*1000),next=action,reason=reason))

    try:
        if finding:
            begin("finding")
            if not revision or finding.revision!=revision or not re.fullmatch(r"[\w.-]{1,60}",finding.id):
                raise ValueError("finding revision")
            turn.measure=finding.describe(revision)
            record("finding",[finding.id],"lookup")
        begin("chapter",*names)
        generation,initial=bounded(hybrid.search,question,root,daw=daw)
        if not generation:
            raise ValueError("index")
        # Search only nominates one passage. It is never itself authority for sharing.
        best=initial[:1]
        if best and best[0]["id"] in required and not g.safe_note(best[0]):
            raise PermissionError
        ids=[r["id"] for r in best if brief.supports(r)]
        if best and not ids and any(r["id"]==best[0]["id"] for r in kb.catalog()):
            rejected.append(best[0]["id"])
        turn.conflict=bool(best and not ids)
        turn.missing.difference_update(ids)
        record("chapter",ids,"expand" if turn.missing else "verify","task_mismatch" if turn.conflict else "")
        paths={sid:[] for sid in ids}
        while turn.missing and turn.replans<MAX_REPLANS:
            turn.replans+=1
            missing=tuple(n for n in names if g.ROUTES[n].sid in turn.missing)
            if graph and not key:
                begin("graph",*missing)
                key=bounded(g.active,root)
                more=bounded(g.walk,root,key,missing)
                tool="graph"
            else:
                begin("refine",*missing)
                # Exact scoped lookup is independent of graph availability.
                version,rows=bounded(kb.lookup,tuple(g.ROUTES[n].sid for n in missing),root)
                if version!=generation or any(not g.safe_note(r) for r in rows):
                    raise PermissionError
                more={r["id"]:[] for r in rows if r["id"] in turn.missing}
                tool="refine"
            if not more or not set(more)<=turn.missing:
                record(tool,[],"ask","no_progress")
                turn.stop="no_progress"
                return turn
            paths.update(more)
            turn.missing.difference_update(more)
            record(tool,list(more),"expand" if turn.missing else "verify")
        if turn.missing:
            raise ValueError("limit")
        begin("verify",*sorted(paths))
        ranked=bounded(g.rank,root,generation,key,names,initial,paths)
        if not ranked.rows or any(not brief.supports(r) for r in ranked.rows):
            raise PermissionError
        used=[r["id"] for r in ranked.rows]
        turn.missing=required-set(used)
        record("verify",used,"ask" if turn.missing else "finish","partial" if turn.missing else "covered")
        turn.result=ranked
        turn.stop=turn.trace[-1].reason
    except (TimeoutError,InterruptedError,PermissionError,ValueError,KeyError,TypeError,OSError,sqlite3.Error) as exc:
        turn.stop=("timeout" if isinstance(exc,TimeoutError) else "cancelled" if isinstance(exc,InterruptedError)
                   else "denied" if isinstance(exc,PermissionError) else "invalid")
        turn.measure=""
        for step in turn.trace:
            step.ids=[]
            step.skipped=[]
        if turn.trace:
            turn.trace[-1].next="stop"
            turn.trace[-1].reason=turn.stop
    return turn
