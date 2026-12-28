"""Short-lived preview tickets. The browser cannot supply facts, prices or case IDs."""
from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass,replace
import os
import re
import time
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter,HTTPException,Request
from pydantic import Field

from coach import knowledge as kb, quota15 as quota, teacher15 as teacher
from coach.budget11 import Budget
from coach.clauses14 import normalized
from coach.gemini11 import PRIVATE,Strict
from .mix_coach import Advice,Question,TeacherTicket15

router=APIRouter(prefix="/teacher15")


class Grant(Strict):
    scope:quota.Scope
    operation:Literal["approve","stop"]


class Ticket(Strict):
    id:str=Field(pattern="^[a-f0-9]{32}$")


class Send(Ticket):
    epoch:str=Field(pattern="^[a-f0-9]{32}$")


@dataclass
class Pending:
    packet:teacher.Packet
    version:str
    chapters:tuple[str,...]
    expires:float
    used:bool=False
    applied:bool=False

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


def draft(q:Question,a:Advice) -> Pending|None:
    from .lesson_plan import private_text
    from .coaching import _blocked
    if (not q.guided or q.context!="studio" or q.daw not in ("FL Studio","") or private_text(q)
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
            ids==("fl-pattern",) and "Ctrl+X" in a.next_action):
        return None
    if parts and all(p.preserve for p in parts) and not alt:
        return None
    style=next((x for x in ("R&B","Pop R&B","Trap","Pop","Modern Pop","Ballad","V-Pop","Neo-Soul")
                if x.casefold()==q.genre.strip().casefold()),"")
    constraints=tuple(p.operation+" "+p.field+" "+p.target for p in parts if p.preserve)
    if any(p.preserve and p.field=="grid" for p in parts):
        constraints+=("keep tempo loop","keep position notes")
    if alt:
        facts=("Không có bộ nén đã xác nhận nhận tín hiệu điều khiển ngoài.",)
        steps=("Hỏi về khả năng nhận tín hiệu điều khiển từ kick.",)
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
        if "fl-edit" in ids and "Ctrl+D" in a.next_action:
            edits=["Bỏ chọn các nốt Piano roll. Giữ nguyên vị trí và trường độ."]
        if "fl-score-log" in ids:
            edits=["Tìm nốt đã chơi còn trong bộ đệm, kiểm trên Pattern trống."]
        if "fl-pattern" in ids and "Ctrl+X" in a.next_action:
            edits=["Tách riêng hi-hat và giữ clap, không ghi đè mẫu có nốt."]
        steps=tuple(edits[:4]) or tuple("Kiểm thao tác "+i for i in ids)
        if any(PRIVATE.search(f) for f in facts):
            return None
    objective="selection" if any(s.startswith("Bỏ chọn") for s in steps) else goal(q.goal+" "+q.question)
    p=teacher.Packet(intent,tuple("S"+str(i) for i in range(len(facts))),steps,facts,q.level,
        style,objective,uuid4().hex[:20],constraints,"uncertain" if alt else "explicit")
    return Pending(p,a.index_version,ids,time.monotonic()+600)


def register(request:Request,item:Pending|None) -> TeacherTicket15|None:
    if not item:
        return None
    tickets:OrderedDict=request.app.state.tickets15
    while tickets and (len(tickets)>=64 or next(iter(tickets.values())).expires<=time.monotonic()):
        tickets.popitem(last=False)
    uid=uuid4().hex
    tickets[uid]=item
    preview={k:list(v) if isinstance(v,tuple) else v for k,v in item.packet.preview().items()}
    return TeacherTicket15(id=uid,preview=preview)


def pending(request:Request,uid:str) -> Pending:
    item=request.app.state.tickets15.get(uid)
    if not item or not item.current():
        raise HTTPException(409,"Dữ kiện đã thay đổi. Hãy hỏi hoặc đo lại.")
    return item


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
    else:
        if not os.getenv("GEMINI_API_KEY","").strip() and not getattr(request.app.state,"mock15",None):
            raise HTTPException(403,"Chưa có khóa.")
        quota.approve(b,item.scope)
    return quota.report(b,item.scope)


@router.post("/follow")
async def follow(request:Request,item:Ticket) -> TeacherTicket15:
    old=pending(request,item.id)
    if old.used and not old.applied or old.packet.follow:
        raise HTTPException(409)
    old.used=True
    old.applied=False
    result=register(request,replace(old,packet=replace(old.packet,follow="easier",level="new"),used=False,applied=False))
    assert result is not None
    return result


@router.post("/send")
async def send(request:Request,item:Send) -> dict:
    if getattr(request.app.state,"trial12",None):
        raise HTTPException(403)
    ticket=pending(request,item.id)
    if ticket.used:
        raise HTTPException(409)
    ticket.used=True
    result=await teacher.generate(ledger(request),ticket.packet,item.id,item.epoch,ticket.current,
        request.is_disconnected,getattr(request.app.state,"matrix15",""),getattr(request.app.state,"mock15",None))
    ticket.applied=result["lesson"] is not None
    return result
