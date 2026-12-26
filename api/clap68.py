"""Opt-in exercise notebook. Persist only onset offsets, no source files."""
from base64 import b64encode
from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Annotated,Literal
from uuid import uuid4
from fastapi import APIRouter,HTTPException,Request
from fastapi.concurrency import run_in_threadpool
from pydantic import Field
from coach.clap68 import offsets,change,render,technical
from coach.practice_score import wav_pair,Score,Note
from .song38 import Notebook
from .classroom import Model
from .mix_coach import CoachClip


class Take(Model):
    delta:list[Annotated[float,Field(gt=-250,lt=250,allow_inf_nan=False)]]=Field(min_length=16,max_length=16)


class ClapState(Model):
    revision:str=Field(default="",max_length=32)
    a:Take|None=None
    b:Take|None=None


class Book(Notebook,ClapState):
    style:Literal["rnb","neo","pop","trap","ballad"]
    target:Literal[0,50]=0
    op:Literal["read","save","forget"]="read"
    consent:bool=False


class ClapRegion(Model):
    bar:int
    comparison:str
    clips:list[CoachClip]


class ClapReply(Model):
    regions:list[ClapRegion]=[]
    state:ClapState
    feedback:str
    action:str
    clips:list[CoachClip]
    exercise:str
    notice:str=""


def ledger(path:Path,q:Book)->ClapState:
    db=path.with_name(path.name+".songs.sqlite3")
    if not db.exists() and q.op=="read":
        return ClapState()
    key=(q.profile,q.project,q.style,q.target)
    with closing(sqlite3.connect(db,timeout=3)) as con,con:
        con.execute("BEGIN IMMEDIATE")
        con.execute("""CREATE TABLE IF NOT EXISTS clap_v1(
            profile TEXT,project TEXT,style TEXT,target INTEGER,body TEXT,
            PRIMARY KEY(profile,project,style,target))""")
        last=con.execute("SELECT body FROM clap_v1 WHERE profile=? AND project=? AND style=? AND target=?",key).fetchone()
        previous=ClapState.model_validate_json(last[0]) if last else ClapState()
        if q.op=="read":
            return previous
        if q.revision!=previous.revision:
            raise HTTPException(409)
        if q.op=="forget":
            con.execute("DELETE FROM clap_v1 WHERE profile=? AND project=? AND style=? AND target=?",key)
            return ClapState()
        if not q.consent or not q.a:
            raise HTTPException(403)
        if previous.a==q.a and previous.b==q.b:
            return previous
        state=ClapState(a=q.a,b=q.b,revision=uuid4().hex)
        con.execute("INSERT OR REPLACE INTO clap_v1 VALUES(?,?,?,?,?)",(*key,state.model_dump_json()))
        return state


def respond(a:Take|None,b:Take|None,target:int,revision:str="")->ClapReply:
    first=a.delta if a else [target]*16
    other=b.delta if b else [target]*16
    i,gain=change(first,other,target)
    bar=i//2
    where=f"ô {bar+1} phách {2+i%2*2}"
    feedback="Đếm 1 · 2 · 3 · 4. Nghe clap ở 2 và 4, kick đánh dấu từng phách."
    action="Trong Piano roll tạo 8 ô, clap nốt MIDI 39 kênh 10. Xuất MIDI từ đầu ô 1, 120 BPM cố định."
    if a:
        diff=first[i]-target
        feedback=f"Đủ 16 vị trí clap. Lệch lớn nhất của A ở {where}, {diff:+g} ms so với mục tiêu."
        action=(f"Trong bản sao Piano roll, kéo riêng clap ở {where} sang "
                +("trái" if diff>0 else "phải")+". Nghe xem hai tiếng còn tách nhau rồi nộp B."
                if diff else "Đã khớp lưới đã chọn. Thử thay velocity và kiểm tra timing lần nữa.")
    if a and not any(v-target for v in first):
        feedback="Đủ 16 vị trí clap. A đã khớp mục tiêu."
    differences=sorted((k for k in range(16) if abs(other[k]-target)>abs(first[k]-target)),
                       key=lambda k:abs(first[k]-target)-abs(other[k]-target)) if b else []
    def detail(k:int)->str:
        delta=other[k]-target
        return (f"ô {k//2+1} phách {2+2*(k%2)} · A {first[k]-target:+g} ms → B {delta:+g} ms "
                +("trễ" if delta>0 else "sớm" if delta<0 else "đúng mốc"))
    if b:
        result="gần hơn" if gain>0 else "xa hơn" if gain<0 else "giữ nguyên độ lệch tuyệt đối"
        feedback+=f" B ở cùng nốt {other[i]-target:+g} ms, {result} {abs(gain):g} ms."
        worse=sum(abs(y-target)>abs(x-target) for k,(x,y) in enumerate(zip(first,other,strict=True)) if k!=i)
        if worse:
            feedback+=f" Có {worse} vị trí khác xa mốc hơn. Nghe lại các ô đó trước khi chọn bản."
        if differences:
            feedback+=f" Xa mốc thêm nhiều nhất ở {detail(differences[0])}."
        if not any(v-target for v in first) and not any(v-target for v in other):
            feedback="Cả A và B đã khớp mục tiêu, giữ nguyên cả 16 vị trí."
        action="So cùng ô ở tốc độ chậm. Thử lại với một pattern khác vào buổi sau."
    samples=wav_pair(render(first,bar),render(other,bar))
    labels=("A · Đã nộp","B · Sửa lại" if b else "Mốc đích") if a else ("Nghe mẫu",)
    clips=[CoachClip(name=name,wav=b64encode(w).decode()) for name,w in zip(labels,samples)]
    regions=[]
    if b:
        for n in dict.fromkeys([bar]+[k//2 for k in differences]):
            rows=[k for k in dict.fromkeys([i]+differences) if k//2==n]
            waves=wav_pair(render(first,n),render(other,n))
            regions.append(ClapRegion(bar=n+1,comparison=" · ".join(detail(k) for k in rows),
                clips=[CoachClip(name=name,wav=b64encode(w).decode()) for name,w in zip(labels,waves)]))
    score=Score(120,8,tuple(Note((1+2*i)*480+round(target*.96),90,39,90,9) for i in range(16)),("Clap",)*8)
    return ClapReply(regions=regions if len(regions)>1 else [],state=ClapState(a=a,b=b,revision=revision),feedback=feedback,action=action,
                     clips=clips,exercise=b64encode(score.midi()).decode())


def router(path:Path)->APIRouter:
    api=APIRouter()
    @api.post("/clap/book")
    def book(q:Book)->ClapReply:
        state=ledger(path,q)
        return respond(state.a,state.b,q.target,state.revision)

    @api.post("/clap/take")
    async def take(request:Request,target:Literal["0","50"])->Take:
        raw=await request.body()
        try:
            return Take(delta=await run_in_threadpool(offsets,raw))
        except ValueError as e:
            raise HTTPException(422,str(e)) from e

    @api.post("/clap/wave")
    async def wave(request:Request)->str:
        return await run_in_threadpool(technical,await request.body())

    @api.post("/clap/compare")
    def compare(q:Book)->ClapReply:
        if q.b and not q.a:
            raise HTTPException(422)
        return respond(q.a,q.b,q.target,q.revision)
    return api
