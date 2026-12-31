"""Small four-layer assignment. Grid evidence is not inferred from stereo audio."""
from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import Field

from .classroom import Conflict, Model
from .song38 import Notebook
from .selfstudy import WaveProof

Degree = Annotated[int, Field(ge=0,le=7)]
Beats = Annotated[list[Degree], Field(min_length=4,max_length=4)]


class PieceBar(Model):
    kick: int = Field(ge=0,le=15)
    clap: int = Field(ge=0,le=15)
    bass: Beats
    harmony: Degree
    melody: Beats


class PieceData(Model):
    bars: list[PieceBar] = Field(min_length=16,max_length=16)
    tonic: Literal[0,2,5,7,9]
    minor: bool
    bpm: int = Field(ge=60,le=160)
    cursor: int = Field(ge=0,le=15)
    support: Literal["blank","four","eight","guided"]
    rationale: str = Field(max_length=500)
    repair: str = Field(max_length=500)
    change_bar: int = Field(ge=1,le=16)
    compared: bool
    fl: bool
    checked: bool
    wave: WaveProof | None
    matches: bool


class PieceWrite(Notebook):
    operation: str = Field(pattern=r"^[a-f0-9-]{36}$")
    revision: int = Field(ge=0)
    submitted: bool
    data: PieceData


class PieceEvidence(Model):
    title: str
    detail: str
    lesson: str
    observed: bool


class PieceTake(Model):
    revision: int
    saved: str
    submitted: bool
    data: PieceData
    evidence: list[PieceEvidence]


def assess(d: PieceData, prior: PieceData | None) -> list[PieceEvidence]:
    bars=d.bars
    active=[i+1 for i,b in enumerate(bars) if b.kick or b.clap or b.harmony or any(b.bass+b.melody)]
    changes=[i+1 for i in range(8) if bars[i]!=bars[i+8]]
    different=bool(changes and active and min(active)<=8<max(active))
    out=[]

    def row(name:str, detail:str, lesson:str, ok:bool)->None:
        out.append(PieceEvidence(title=name,detail=detail,lesson=lesson,observed=ok))

    row("Cấu trúc",f"{len(active)}/16 ô có sự kiện. Ô khác giữa hai nửa · {', '.join(map(str,changes)) or 'chưa có'}. Kiểm khoảng nghỉ bằng tai.","F04.08",different)
    for title,unit,positions in [
        ("Trống","F04.05",[i+1 for i,b in enumerate(bars) if b.kick or b.clap]),
        ("Bass","F04.06",[i+1 for i,b in enumerate(bars) if any(b.bass)]),
        ("Hòa âm","F03.02",[i+1 for i,b in enumerate(bars) if b.harmony]),
        ("Giai điệu","F03.06",[i+1 for i,b in enumerate(bars) if any(b.melody)])]:
        row(title,"Lưới · ô "+(", ".join(map(str,positions)) or "chưa đặt"),unit,bool(positions))
    progression=[b.harmony for b in bars if b.harmony]
    row("Chuyển hợp âm",f"{len(set(progression))} bậc khác nhau · "+
        ("đã ghi lý do, chờ người nghe" if d.rationale.strip() else "cần ghi lý do"),"F03.03",
        len(set(progression))>1 and bool(d.rationale.strip()))
    i=d.change_bar-1
    revised=prior is not None and prior.bars[i]!=bars[i]
    row("Tự sửa",f"Ô {i+1} · "+("lưới khác A" if revised else "chưa thấy thay đổi so với A")+
        (" · tự báo đã nghe A/B" if d.compared else " · cần nghe A/B"),"F03.09",bool(d.compared and revised and d.repair.strip()))
    w=d.wave
    row("Bản xuất", (f"{w.seconds:.2f} s · đỉnh {w.peak:.3f} · "+
        ("khớp WAV dựng từ lưới" if d.matches else "chưa khớp lưới") if w else "Chưa đo WAV")+
        (" · tự báo đã nghe lại" if d.checked else " · cần nghe lại"),"F05.09",
        bool(w and w.peak and abs(w.seconds-3840/d.bpm)<.01 and d.matches and d.checked))
    return out


def inspect_pieces(db: sqlite3.Connection) -> int:
    total=0
    for profile,project,revision,op,body in db.execute("SELECT profile,project,revision,operation,body FROM foundation_piece"):
        item=PieceWrite.model_validate_json(body)
        if (item.profile,item.project,item.revision+1,item.operation)!=(profile,project,revision,op):
            raise ValueError("Broken piece history")
        total+=1
    return total


def pieces(path:Path, key:Notebook)->list[PieceTake]:
    side=path.with_name(path.name+".songs.sqlite3")
    args=(key.profile,key.project)
    writing=isinstance(key,PieceWrite)
    if not side.exists() and not writing:
        return []
    with closing(sqlite3.connect(side,timeout=3)) as db,db:
        db.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
        if isinstance(key,PieceWrite):
            db.execute("""CREATE TABLE IF NOT EXISTS foundation_piece(
                profile TEXT,project TEXT,revision INTEGER,operation TEXT,body TEXT,
                saved TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(profile,project,revision),
                UNIQUE(profile,project,operation))""")
            found=db.execute("SELECT body FROM foundation_piece WHERE profile=? AND project=? AND operation=?",
                             (*args,key.operation)).fetchone()
            if found:
                if PieceWrite.model_validate_json(found[0])!=key:
                    raise Conflict()
            else:
                latest=db.execute("SELECT max(revision) FROM foundation_piece WHERE profile=? AND project=?",args).fetchone()[0]
                if (latest or 0)!=key.revision:
                    raise Conflict()
                db.execute("INSERT INTO foundation_piece(profile,project,revision,operation,body) VALUES(?,?,?,?,?)",
                           (*args,key.revision+1,key.operation,key.model_dump_json()))
        elif not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='foundation_piece'").fetchone():
            return []
        history=[]
        previous=sent=None
        for revision,saved,body in db.execute("SELECT revision,saved,body FROM foundation_piece WHERE profile=? AND project=? ORDER BY revision",args):
            item=PieceWrite.model_validate_json(body)
            history.append(PieceTake(revision=revision,saved=saved+"Z",submitted=item.submitted,
                                     data=item.data,evidence=assess(item.data,sent or previous)))
            previous=item.data
            if item.submitted:
                sent=item.data
        return history


def piece_router(path:Path)->APIRouter:
    router=APIRouter(prefix="/foundation")

    @router.post("/piece")
    def read(item:Notebook)->list[PieceTake]:
        return pieces(path,item)

    @router.put("/piece")
    def save(item:PieceWrite)->list[PieceTake]:
        return pieces(path,item)

    return router
