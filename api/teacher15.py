"""Short-lived preview tickets. The browser cannot supply facts, prices or case IDs."""
from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass,replace
from hashlib import sha256
import os
import re
import time
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter,HTTPException,Request
from pydantic import Field

from coach import knowledge as kb, quota15 as quota, teacher15 as teacher
from coach.budget11 import Budget
from coach.clauses14 import normalized, cancelled
from coach.gemini11 import PRIVATE,Strict
from .mix_coach import Advice,Question,TeacherTicket15

router=APIRouter(prefix="/teacher15")


class Grant(Strict):
    scope:quota.Scope
    operation:Literal["approve","stop"]


class Ticket(Strict):
    id:str=Field(pattern="^[a-f0-9]{32}$")


class Follow(Ticket):
    choice:Literal["easier","second","masked","reversed"]="easier"


class Send(Ticket):
    epoch:str=Field(pattern="^[a-f0-9]{32}$")


@dataclass
class Session:
    original:teacher.Packet
    owner:str
    expires:float
    latest:str=""
    prior:tuple[str,...]=()


@dataclass
class Pending:
    packet:teacher.Packet
    version:str
    chapters:tuple[str,...]
    expires:float
    used:bool=False
    applied:bool=False
    session:str=""
    context:bytes=b""

    def current(self) -> bool:
        if time.monotonic()>=self.expires:
            return False
        if not self.chapters:
            return True
        try:
            version,rows=kb.lookup(self.chapters,kb.DEFAULT)
            return version==self.version and tuple(r["id"] for r in rows)==self.chapters
        except Exception:
            return False


def goal(text:str) -> str:
    line=normalized(text)
    return ", ".join(n for k,n in (
        ("vocal|giong|loi","vocal"),("groove|nhip|phach|timing","timing"),
        ("kick","kick"),("bass|808","bass"),("mono","mono"),("hook|chorus","hook"),
        ("ro|sang","clarity"),("can bang|mix","balance"),("khoang trong|tho","space"),
        ("luyen tai|nghe","listen"),("hat|snare|trong","drums"))
        if re.search(r"\b(?:"+k+r")\b",line)) or "practice"


def context_id(q:Question) -> bytes:
    # Used only for equality. The raw goal and genre stay out of RAM session data.
    return sha256(repr((q.level,q.daw,q.goal,q.genre,q.context)).encode()).digest()


def draft(q:Question,a:Advice) -> Pending|None:
    from .lesson_plan import private_text
    from .windows14 import SELECT
    from .coaching import _blocked
    if (cancelled(q.question) or not q.guided or q.context!="studio" or q.daw not in ("FL Studio","") or private_text(q)
        or a.routing=="restricted" or a.choices or a.clips or q.apply_preview or q.cloud or q.local
        or a.first_song or a.preview_revision or a.conversation and a.conversation.composition
        or any(_blocked(s,"") or PRIVATE.search(s) for s in (q.question,q.goal,q.genre))
        or re.search(r"\b(?:abx|dap an|nghe mu|cham diem|bai thi|kiem tra tai|tep rieng|mat khau)\b",normalized(" ".join((q.question,q.goal,q.genre))))):
        return None
    alt=a.conversation and a.conversation.subject=="duck_alt"
    ids=tuple(dict.fromkeys(s.id.partition(":")[0] for s in a.sources[:4]))
    # Re-fetch only public editorial metadata. Never send the full note or question.
    if not alt and (not ids or a.scope not in ("knowledge","guide")):
        return None
    parts=q.clauses()
    if re.search(r"\bclap\b",normalized(q.question)) and not (
            ids==("fl-velocity",) and a.conversation and a.conversation.drum_moves or
            ids==("fl-pattern",) and q.pattern() and not q.pattern().question or
            ids==("fl-edit",) and any(p.target=="clap" and p.field=="length" for p in parts)):
        return None
    if parts and all(p.preserve for p in parts) and not alt and not q.pattern():
        return None
    style=next((x for x in ("R&B","Pop R&B","Trap","Pop","Modern Pop","Ballad","V-Pop","Neo-Soul")
                if x.casefold()==q.genre.strip().casefold()),"")
    constraints=tuple(p.operation+" "+p.field+" "+p.target for p in parts if p.preserve)
    if any(p.preserve and p.field=="grid" for p in parts):
        constraints+=("keep tempo loop","keep position notes")
    if any(p.field=="tempo" and p.preserve for p in parts) and "keep tempo loop" not in constraints:
        constraints+=("keep tempo loop",)
    if alt:
        facts=("Chưa xác nhận bộ nén có đầu vào ngoài. Chưa có bản thu để kết luận về che lấp.",)
        steps=(a.next_action,a.verify)
        constraints=("avoid limiter",)
        intent="sidechain"
    else:
        version,rows=kb.lookup(ids,kb.DEFAULT)
        if version!=a.index_version or len(rows)!=len(ids):
            return None
        facts=tuple(r["id"]+" · "+r["section"][:75] for r in rows)
        intent="FL Studio"
        edits=[f"{p.field} {p.target} {p.direction:+d} {p.scope}" for p in parts
               if p.operation=="edit" and p.direction and p.field in ("force","length","gain","tempo")]
        if a.conversation and a.conversation.drum_moves:
            edits=[f"force {m.target} {m.direction:+d} "+("ramp" if m.ramp else "selection") for m in a.conversation.drum_moves]
        if "fl-edit" in ids and any(s.startswith("length ") for s in edits):
            constraints=tuple(dict.fromkeys((*constraints,"keep position notes",
                                             *("keep force "+s.split()[1] for s in edits if s.startswith("length ")))))
        if "fl-edit" in ids and a.next_action==SELECT.step:
            edits=[SELECT.step]
        if "fl-score-log" in ids:
            edits=["Tìm nốt đã chơi còn trong bộ đệm, kiểm trên Pattern trống."]
        if "fl-pattern" in ids and (plan:=q.pattern()):
            if plan.question:
                return None
            edits=[plan.step()]
            constraints=(f"keep {plan.held} in {plan.source}","only empty destination",)
        steps=tuple(edits[:4]) or tuple("Kiểm thao tác "+i for i in ids)
        if any(PRIVATE.search(f) for f in facts):
            return None
    objective="selection" if not alt and steps==(SELECT.step,) else goal(q.goal+" "+q.question)
    p=teacher.Packet(intent,tuple("S"+str(i) for i in range(len(facts))),steps,facts,q.level,
        style,objective,uuid4().hex[:20],constraints,"uncertain" if alt else "explicit")
    return Pending(p,a.index_version,ids,time.monotonic()+600,context=context_id(q))


def owner(request:Request) -> str:
    value=request.headers.get("x-study15","")
    if value and not re.fullmatch("[a-f0-9]{32}",value):
        raise HTTPException(422)
    return value


def forget(request:Request,sid:str) -> None:
    state=request.app.state
    if session:=state.sessions15.pop(sid,None):
        state.tickets15.pop(session.latest,None)


def register(request:Request,item:Pending|None) -> TeacherTicket15|None:
    state=request.app.state
    sessions:OrderedDict[str,Session]=state.sessions15
    tab=owner(request)
    if not item or not item.session:
        for sid,session in list(sessions.items()):
            if session.expires<=time.monotonic() or tab and session.owner==tab:
                forget(request,sid)
        if not item:
            return None
        while len(sessions)>=64:
            forget(request,next(iter(sessions)))
        item.session=uuid4().hex
        sessions[item.session]=Session(item.packet,tab,item.expires)
    session=sessions[item.session]
    state.tickets15.pop(session.latest,None)
    uid=session.latest=uuid4().hex
    state.tickets15[uid]=item
    preview={k:list(v) if isinstance(v,tuple) else v for k,v in item.packet.preview().items()}
    return TeacherTicket15(id=uid,preview=preview)


def active(request:Request,item:Pending,uid:str) -> bool:
    session=request.app.state.sessions15.get(item.session)
    return bool(session and session.latest==uid and session.owner==owner(request) and item.current())


def pending(request:Request,uid:str) -> Pending:
    item=request.app.state.tickets15.get(uid)
    if not item or not active(request,item,uid):
        raise HTTPException(409,"Dữ kiện đã thay đổi. Hãy hỏi hoặc đo lại.")
    return item


@router.post("/close")
def close(request:Request,item:Ticket) -> dict:
    current=request.app.state.tickets15.get(item.id)
    if current and active(request,current,item.id):
        forget(request,current.session)
    return {}


def ledger(request:Request) -> Budget:
    return getattr(request.app.state,"quota15",None) or Budget(request.app.state.library11)


@router.get("")
def status(request:Request) -> dict:
    scope="matrix" if getattr(request.app.state,"matrix15","") else "daily"
    return {**quota.report(ledger(request),scope),"configured":bool(os.getenv("GEMINI_API_KEY","").strip()),
            "simulation":getattr(request.app.state,"mock15",None) is not None}


@router.post("/grant")
def grant(request:Request,item:Grant) -> dict:
    if getattr(request.app.state,"trial12",None) or getattr(request.app.state,"matrix15",""):
        raise HTTPException(403)
    b=ledger(request)
    if item.operation=="stop":
        quota.revoke(b,item.scope)
        if item.scope=="daily":
            for sid in list(request.app.state.sessions15):
                forget(request,sid)
    else:
        if not os.getenv("GEMINI_API_KEY","").strip() and not getattr(request.app.state,"mock15",None):
            raise HTTPException(403,"Chưa có khóa.")
        quota.approve(b,item.scope)
    return quota.report(b,item.scope)


@router.post("/follow")
def follow(request:Request,item:Follow) -> TeacherTicket15:
    return advance(request,item)


def advance(request:Request,item:Follow) -> TeacherTicket15:
    old=pending(request,item.id)
    p=old.packet
    if (old.used and not old.applied or len(p.reported)>=2 or item.choice==p.follow
            or item.choice=="second" and p.focus or item.choice=="masked" and p.tried):
        raise HTTPException(409)
    targets=[s.split()[1] for s in p.steps if s.startswith("force ")]
    target=p.focus
    tried=p.tried
    if item.choice=="second":
        if len(targets)<2:
            raise HTTPException(409,"Cần hai kênh để chọn kênh thứ hai.")
        target=targets[1]
        report="unclear"
    elif item.choice=="masked":
        if not target and len(targets)!=1:
            raise HTTPException(409,"Bạn đã nghe riêng kênh nào?")
        target=target or targets[0]
        tried+=("solo "+target,)
        report="masked in mix"
    elif item.choice=="reversed":
        if p.intent!="WAV" or p.basis not in ("gain","pair"):
            raise HTTPException(409,"Cần so hai bản cùng đoạn.")
        tried+=("reverse AB",)
        report="indistinct"
    else:
        report="needs simpler example"
    taught=p.taught+((p.follow or "initial",) if old.applied else ())
    updated=replace(p,follow=item.choice,focus=target,tried=tried,
                    reported=p.reported+(report,),taught=taught)
    result=register(request,replace(old,packet=updated,used=False,applied=False))
    assert result is not None
    return result


def written(request:Request,q:Question) -> tuple[Question,Follow|None]:
    """Reconstruct only the server-owned drum turn, including a prior button selection."""
    from .turn36 import Conversation, DrumMove, drum_follow
    choice=drum_follow(q.question)
    if not choice or not q.guided or q.local or q.cloud or q.context!="studio" or q.apply_preview:
        return q,None
    revision=q.conversation.revision if q.conversation else ""
    state=request.app.state
    for session in reversed(state.sessions15.values()):
        if session.owner!=owner(request) or session.original.revision!=revision:
            continue
        old=state.tickets15.get(session.latest)
        if not old:
            break
        if old.context!=context_id(q) or not old.current():
            forget(request,old.session)
            break
        if old.used and not old.applied:
            break
        moves=[]
        for step in old.packet.steps:
            if step.startswith("force "):
                _,target,direction,scope=step.split()
                moves.append(DrumMove(target=target,direction=int(direction),ramp=scope=="ramp"))
        if choice=="masked" and old.packet.focus:
            moves=[m for m in moves if m.target==old.packet.focus]
        if choice=="second" and len(moves)!=2 or choice=="masked" and len(moves)!=1:
            break
        clean=Conversation(revision=revision,drum_moves=moves,subject="drums")
        return q.model_copy(update={"conversation":clean}),Follow(id=session.latest,choice=choice)
    # No trusted antecedent. The client cannot grant itself a new evidence packet.
    return q.model_copy(update={"conversation":None}),None


def chat_preview(request:Request,q:Question,reply:Advice,drafted:Pending|None,
                 prior:Follow|None) -> TeacherTicket15|None:
    from .turn36 import drum_follow
    if drum_follow(q.question):
        if not prior or not drafted or not reply.conversation or not reply.conversation.drum_moves:
            return None
        try:
            return advance(request,prior)
        except HTTPException:
            return None
    if drafted and reply.conversation and reply.conversation.drum_moves:
        reply.conversation.revision=drafted.packet.revision
    return register(request,drafted)


@router.post("/send")
async def send(request:Request,item:Send) -> dict:
    from starlette.concurrency import run_in_threadpool
    if getattr(request.app.state,"trial12",None):
        raise HTTPException(403)
    ticket=pending(request,item.id)
    if ticket.used:
        raise HTTPException(409)
    ticket.used=True
    session=request.app.state.sessions15[ticket.session]
    budget=await run_in_threadpool(ledger,request)
    result=await teacher.generate(budget,ticket.packet,item.id,item.epoch,lambda:active(request,ticket,item.id),
        request.is_disconnected,getattr(request.app.state,"matrix15",""),getattr(request.app.state,"mock15",None),session.prior)
    ticket.applied=result["lesson"] is not None
    if ticket.applied:
        session.prior+=tuple(teacher.line_hash(result["lesson"][key]) for key in ("exercise","explanation"))
    return result
