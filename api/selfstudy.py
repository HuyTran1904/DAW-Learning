"""Offline course. No model client, student media or changes to legacy grading."""
from contextlib import closing
from functools import lru_cache
from pathlib import Path
import sqlite3
from hashlib import sha256
from io import BytesIO
import soundfile as sf
import numpy as np
from coach.audio import MAX_SOURCE_SECONDS, inspect_audio
from fastapi import Request
from starlette.concurrency import run_in_threadpool
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import Field

from coach import curriculum
from .song38 import Notebook, Model


class Unit(Model):
    id: str
    module: str
    mode: int
    question: str
    method: str
    level: int
    legacy: list[str]
    prior: str
    version: int
    minutes: int
    goal: str
    listen: str
    theory: str
    test: str
    fix: str
    transfer: str


def table(name: str) -> list[list[str]]:
    rows = Path(curriculum.__file__).with_name(name + ".tsv").read_text("utf8").splitlines()
    return [line.split("\t") for line in rows if line and not line.startswith("#")]


@lru_cache
def catalog() -> dict[str, Unit]:
    modules = {k:(name,modes,question,method) for k,name,modes,question,method in table("selfmodules")}
    links = table("selflinks")
    units = {}
    for uid, minutes, goal, listen, theory, test, fix, transfer in sorted(table("selfstudy")):
        if uid in units:
            raise ValueError(uid)
        name,modes,question,method=modules[uid[:3]]
        units[uid] = Unit(id=uid, module=name, mode=int(modes[int(uid[-2:])-1]), question=question,
                          method=method, level="ZFPIAR".index(uid[0]),
                          legacy=[k for k, dest in links if dest == uid], version=1,
                          prior="", minutes=int(minutes), goal=goal, listen=listen,
                          theory=theory, test=test, fix=fix, transfer=transfer)
    ordered = sorted(units.values(), key=lambda u: (u.level, u.id))
    for before, after in zip(ordered, ordered[1:]):
        after.prior = before.id
    return {u.id: u for u in ordered}


class WaveProof(Model):
    slot: Literal["A", "B", "C"]
    digest: str = Field(pattern="^[0-9a-f]{64}$")
    seconds: float = Field(gt=0, le=1800)
    peak: float = Field(ge=0, le=100)
    rate: int = Field(ge=8000, le=384000)


class Deliverable(Model):
    name: str = Field(max_length=100)
    origin: str = Field(max_length=160)
    first: str = Field(max_length=160)
    response: str = Field(max_length=320)
    final: str = Field(max_length=160)
    receipt: str = Field(max_length=320)
    source: Literal["self", "scenario", "listener"]


class StudyLog(Model):
    unit: str
    version: int
    brief: int = Field(ge=1, le=9999)
    help: int = Field(ge=0, le=3)
    state: Literal["read", "draft", "submitted", "checked", "skipped"]
    marker: str = Field(max_length=400)
    choice: Literal["", "A", "B", "C", "own"]
    reason: str = Field(max_length=1200)
    result: str = Field(max_length=1200)
    confidence: str = Field(max_length=100)
    product: str = Field(max_length=160)
    files: list[WaveProof] = Field(max_length=3)
    ratings: list[int] = Field(max_length=6)
    context: str = Field(max_length=500)
    feedback: str = Field(max_length=1200)
    timing: str = Field(max_length=6000)
    independent: bool
    style: str = Field(default="",max_length=80)
    works: list[Deliverable] = Field(default_factory=list,max_length=5)
    handover: str = Field(default="",max_length=1500)
    observation: str = Field(default="",max_length=100)


class StudyLogWrite(Notebook):
    parent: int = Field(ge=0)
    entry: StudyLog


class RecordEntry(Model):
    revision: int
    saved: str
    entry: StudyLog


def validate(entry: StudyLog, previous: list[RecordEntry]) -> None:
    if not previous and entry.brief != 1:
        raise HTTPException(422)
    unit = catalog().get(entry.unit)
    if not unit or unit.version != entry.version:
        raise HTTPException(409)
    if previous:
        last = previous[-1].entry
        if not last.brief <= entry.brief <= last.brief+1 or (last.brief == entry.brief and entry.help < last.help):
            raise HTTPException(409)
    if entry.brief > 1 and not any(r.entry.brief == 1 and r.entry.state == "checked" for r in previous):
        raise HTTPException(422)
    if len({f.slot for f in entry.files}) != len(entry.files) or len({f.digest for f in entry.files}) != len(entry.files):
        raise HTTPException(422)
    if entry.choice in ("A","B","C") and entry.choice not in {f.slot for f in entry.files}:
        raise HTTPException(422)
    if entry.independent and entry.state != "checked":
        raise HTTPException(422)
    if len(entry.ratings)!=6 or not all(-1<=v<=3 for v in entry.ratings):
        raise HTTPException(422)
    if entry.state == "skipped" and not entry.reason.strip():
        raise HTTPException(422)
    if entry.state not in ("submitted", "checked"):
        return
    slots = {f.slot for f in entry.files if f.peak > 0}
    need = {"Z01.08": {"A"}, "P02.06": {"A", "B"}, "A01.10": {"A", "B"}}.get(entry.unit, set())
    if not need <= slots or not entry.product.strip() or not entry.marker.strip():
        raise HTTPException(422)
    if entry.state == "submitted":
        return
    if entry.unit == "A01.10" and entry.brief == 1 and (
        "C" not in slots or not entry.feedback.strip() or not any(
            r.entry.state == "submitted" and r.entry.brief == 1 and
            {f.slot:f.digest for f in r.entry.files if f.slot != "C"} ==
            {f.slot:f.digest for f in entry.files if f.slot != "C"} for r in previous)):
        raise HTTPException(422)
    if not (entry.reason.strip() and entry.result.strip() and entry.confidence.strip()
            and entry.choice and len(entry.ratings) == 6 and all(0 <= n <= 3 for n in entry.ratings)):
        raise HTTPException(422)
    required = {"Z02.10":1, "F05.10":5, "P07.10":5, "I08.10":5, "A08.10":3, "R05.10":3}
    count = required.get(entry.unit,0) if entry.brief == 1 else 0
    if count:
        for field in ("name","final"):
            names = {getattr(w,field).strip().casefold() for w in entry.works}
            if len(names) < count or "" in names:
                raise HTTPException(422)
        if any(not all(v.strip() for v in (w.origin,w.first,w.response,w.receipt))
               or w.first.strip().casefold() == w.final.strip().casefold() for w in entry.works):
            raise HTTPException(422)
        if entry.unit == "R05.10" and (not entry.handover.strip() or not previous
                                     or not any(r.entry.state == "submitted" for r in previous)):
            raise HTTPException(422)
    if entry.independent:
        old = [r.entry for r in previous if r.entry.brief < entry.brief]
        used = {f.digest for e in old for f in e.files}
        if (entry.brief < 2 or entry.help or not entry.context.strip()
                or not any(e.state == "checked" for e in old)
                or any(e.product.strip().casefold() == entry.product.strip().casefold() for e in old)
                or any(f.digest in used for f in entry.files)):
            raise HTTPException(422)


def history(path: Path, key: Notebook) -> list[RecordEntry]:
    db = path.with_name(path.name + ".songs.sqlite3")
    writing = isinstance(key, StudyLogWrite)
    if not db.exists() and not writing:
        return []
    with closing(sqlite3.connect(db, timeout=3)) as con, con:
        con.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
        if not writing and not con.execute("SELECT 1 FROM sqlite_master WHERE name='self_v1'").fetchone():
            return []
        con.execute("""CREATE TABLE IF NOT EXISTS self_v1 (
            profile TEXT, project TEXT, unit TEXT, revision INTEGER, payload TEXT,
            saved TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(profile, project, unit, revision))""")
        pair = key.profile, key.project
        query = "SELECT revision,saved,payload FROM self_v1 WHERE profile=? AND project=?"
        def read(uid: str | None = None) -> list[RecordEntry]:
            sql = query + (" AND unit=?" if uid else "") + " ORDER BY rowid"
            return [RecordEntry(revision=i, saved=t+"Z", entry=StudyLog.model_validate_json(data))
                    for i, t, data in con.execute(sql, (*pair, uid) if uid else pair)]
        if isinstance(key, StudyLogWrite):
            e = key.entry
            previous = read(e.unit)
            if len(previous) != key.parent:
                if len(previous) == key.parent+1 and previous[-1].entry == e:
                    return read()
                raise HTTPException(409)
            validate(e, previous)
            con.execute("INSERT INTO self_v1(profile,project,unit,revision,payload) VALUES(?,?,?,?,?)",
                        (*pair, e.unit, key.parent+1, e.model_dump_json()))
        return read()


def self_router(path: Path) -> APIRouter:
    router = APIRouter(prefix="/self")

    @router.post("/groove")
    async def groove(request: Request, size: int) -> list[str]:
        from coach.onsets import groove_report
        data = await request.body()
        if not 0 < size < len(data):
            raise HTTPException(422)
        return await run_in_threadpool(groove_report, data[:size], data[size:])

    @router.post("/wave")
    async def wave(request: Request, slot: Literal["A", "B", "C"]) -> WaveProof:
        return await run_in_threadpool(proof, await request.body(), slot)

    @router.get("/units")
    def units() -> list[Unit]:
        return list(catalog().values())

    @router.post("/read")
    def read(item: Notebook) -> list[RecordEntry]:
        return history(path, item)

    @router.put("/save")
    def save(item: StudyLogWrite) -> list[RecordEntry]:
        return history(path, item)

    return router

def proof(data: bytes, slot: Literal["A", "B", "C"]) -> WaveProof:
    info = inspect_audio(data)
    if info.container not in {"WAV","WAVEX"} or info.seconds > MAX_SOURCE_SECONDS:
        raise ValueError("WAV")
    peak = 0.
    digest = sha256()
    with sf.SoundFile(BytesIO(data)) as src:
        for block in src.blocks(blocksize=65536, dtype="float32"):
            value = float(np.max(np.abs(block)))
            if not np.isfinite(value):
                raise ValueError("Invalid samples")
            peak = max(peak, value)
            digest.update(block.tobytes())
    return WaveProof(slot=slot, peak=peak, rate=info.rate, seconds=info.seconds, digest=digest.hexdigest())
