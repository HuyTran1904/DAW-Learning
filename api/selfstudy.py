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

from coach import abx_history, curriculum, course13
from .song38 import Notebook, Model
from .depth91 import DeepLesson, ids, lesson
from .spectrum91 import BandReport, LevelReport, measure_bands, measure_levels
from .key_measure import KeyReport, measure_keys


class UnitCard(Model):
    durations: list[int] = []
    id: str
    module: str
    mode: int
    level: int
    legacy: list[str]
    prior: str
    version: int
    minutes: int
    goal: str
    listen: str


class Unit(UnitCard):
    legacy_listen: str | None = None
    legacy_mode: int | None = None
    question: str
    method: str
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
        original = int(modes[int(uid[-2:])-1])
        course = lesson(uid) if uid in ids() else None
        changed = course is not None and course.creation is not None
        objective = course.objective if course is not None else None
        units[uid] = Unit(durations=list(course.minutes) if course else [],id=uid, module=name, mode=5 if changed else original,
                          legacy_mode=original if changed else None, question=question,
                          method=method, level="ZFPIAR".index(uid[0]),
                          legacy=[k for k, dest in links if dest == uid], version=91 if uid in ids() else 1,
                          prior="", minutes=sum(lesson(uid).minutes[:2]) if uid in ids() else int(minutes), goal=goal,
                          listen=objective or listen, legacy_listen=listen if objective else None,
                          theory=theory, test=test, fix=fix, transfer=transfer)
    ordered = sorted(units.values(), key=lambda u: (u.level, u.id))
    for before, after in zip(ordered, ordered[1:]):
        after.prior = before.id
    return {u.id: u for u in ordered}


class BlindReading(Model):
    session: str
    focus: str | None
    matched: bool | None
    start_a: float
    start_b: float
    seconds: float
    gain_a: float
    gain_b: float
    targets: str
    choices: str
    score: int


def read_blind(data: bytes) -> BlindReading:
    # Read a learner-selected export only. Never import to the shared ABX library.
    trial = abx_history.parse(data)
    a, b, duration, ga, gb = trial.cue
    return BlindReading(
        session=trial.token, focus=abx_history.TOPICS.get(trial.metric),
        matched=(trial.matched == "1") if trial.matched else None,
        start_a=a, start_b=b, seconds=duration, gain_a=ga, gain_b=gb,
        targets="".join(x for x, _ in trial.answers),
        choices="".join(c for _, c in trial.answers),
        score=trial.score,
    )


class WaveProof(Model):
    slot: Literal["A", "B", "C"]
    digest: str = Field(pattern="^[0-9a-f]{64}$")
    seconds: float = Field(gt=0, le=1800)
    peak: float = Field(ge=0, le=100)
    rate: int = Field(ge=8000, le=384000)
    channels: Literal[1, 2] | None = None
    subtype: str | None = Field(default=None, max_length=32)
    leading_zero: int | None = Field(default=None, ge=0, le=57_600_000)
    trailing_zero: int | None = Field(default=None, ge=0, le=57_600_000)


class Deliverable(Model):
    approach_a: str = Field(default="", max_length=320)
    approach_b: str = Field(default="", max_length=320)
    code: str = Field(default="",max_length=80)
    location: str = Field(default="",max_length=180)
    delivery: str = Field(default="",max_length=320)
    name: str = Field(max_length=100)
    origin: str = Field(max_length=160)
    first: str = Field(max_length=160)
    response: str = Field(max_length=320)
    final: str = Field(max_length=160)
    receipt: str = Field(max_length=320)
    source: Literal["self", "scenario", "listener"]


class StudyAnswer(Model):
    prompt: str = Field(min_length=1, max_length=300)
    value: str = Field(max_length=600)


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
    participant: Literal["", "solo", "scenario", "collaboration"] = ""
    style: str = Field(default="",max_length=80)
    works: list[Deliverable] = Field(default_factory=list,max_length=5)
    handover: str = Field(default="",max_length=1500)
    observation: str = Field(default="",max_length=100)
    answers: list[StudyAnswer] = Field(default_factory=list, max_length=8)
    route: Literal["learn","guide","solo"] = "learn"
    challenge: Literal["main","practice","recall","week"] = "main"
    step: int = Field(default=0, ge=0, le=50)


class StudyLogWrite(Notebook):
    parent: int = Field(ge=0)
    entry: StudyLog


class RecordEntry(Model):
    revision: int
    saved: str
    entry: StudyLog


# Frozen v1 contract for replay and for finishing an existing legacy attempt.
_V1_WAV = {"Z01.08": {"A"}, "P02.06": {"A", "B"}, "A01.10": {"A", "B"}}


def validate(entry: StudyLog, previous: list[RecordEntry]) -> None:
    if not previous and entry.brief != 1:
        raise HTTPException(422)
    unit = catalog().get(entry.unit)
    if not unit or entry.version not in (1, unit.version):
        raise HTTPException(409)
    course = lesson(entry.unit) if entry.version == 91 else None
    if course:
        if (entry.brief == 1) != (entry.challenge == "main"):
            raise HTTPException(422)
        if entry.step >= len(course.steps):
            raise HTTPException(422)
        if entry.answers and [a.prompt for a in entry.answers] != course.evidence:
            raise HTTPException(422)
    if previous and previous[-1].entry.version > entry.version:
        raise HTTPException(409)
    if previous:
        last = previous[-1].entry
        if last.version == 91 and last.brief == entry.brief and last.challenge != entry.challenge:
            raise HTTPException(409)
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
    if len(entry.ratings)!=6 or not all((-2 if course else -1)<=v<=3 for v in entry.ratings):
        raise HTTPException(422)
    if entry.state == "skipped" and not entry.reason.strip():
        raise HTTPException(422)
    if entry.state not in ("submitted", "checked"):
        return
    slots = {f.slot for f in entry.files if f.peak > 0}
    need = set(course.required) if course else _V1_WAV.get(entry.unit, set())
    if course:
        if any(f.seconds > MAX_SOURCE_SECONDS for f in entry.files):
            raise HTTPException(422)
        if course.measure == "stereo" and any(f.channels != 2 for f in entry.files):
            raise HTTPException(422, "Cần WAV hai kênh để kiểm Mid và Side.")
        if course.participation and not entry.participant:
            raise HTTPException(422, "Chọn hình thức tham gia của lượt này.")
        if course.media == "none" and entry.files:
            raise HTTPException(422)
        if course.media in ("pair","triple","revision") and entry.files:
            lengths = [f.seconds for f in entry.files]
            if max(lengths) - min(lengths) > .05:
                raise HTTPException(422)
        if len(entry.answers) != len(course.evidence) or any(not a.value.strip() for a in entry.answers):
            raise HTTPException(422)
    if not need <= slots or not entry.product.strip() or not entry.marker.strip():
        raise HTTPException(422)
    if course and course.media not in {"experiment","triple","revision"} and any(f.slot=="C" for f in entry.files):
        raise HTTPException(422)
    if course and course.media == "revision" and any(f.slot=="C" for f in entry.files) and (
        entry.brief != 1 or "C" not in slots or not any(
            r.entry.state == "submitted" and r.entry.brief == entry.brief and
            {f.slot:f.digest for f in r.entry.files if f.slot != "C"} ==
            {f.slot:f.digest for f in entry.files if f.slot != "C"} for r in previous)):
        raise HTTPException(422)
    if entry.state == "submitted":
        return
    if (course.media == "revision" if course else entry.unit == "A01.10") and entry.brief == 1 and (
        "C" not in slots or not entry.feedback.strip() or not any(
            r.entry.state == "submitted" and r.entry.brief == 1 and
            {f.slot:f.digest for f in r.entry.files if f.slot != "C"} ==
            {f.slot:f.digest for f in entry.files if f.slot != "C"} for r in previous)):
        raise HTTPException(422)
    if course:
        rated = [entry.ratings[c.axis] for c in course.criteria]
        if -1 in rated or max(rated) < 0 or any(
            n != -1 and all(c.axis != i for c in course.criteria) for i,n in enumerate(entry.ratings)
        ):
            raise HTTPException(422)
    if not (entry.reason.strip() and entry.result.strip() and entry.confidence.strip()
            and entry.choice and len(entry.ratings) == 6 and (course or all(0 <= n <= 3 for n in entry.ratings))):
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
        if course:
            codes = {w.code.strip().casefold() for w in entry.works}
            if "" in codes or len(codes) != len(entry.works):
                raise HTTPException(422)
            if entry.unit == "A08.10" and any(
                not w.approach_a.strip() or not w.approach_b.strip()
                or w.approach_a.strip().casefold() == w.approach_b.strip().casefold()
                for w in entry.works
            ):
                raise HTTPException(422, "Ghi hai hướng khác nhau cho mỗi đề.")
            if entry.unit == "R05.10":
                from pathlib import PureWindowsPath
                paths = {PureWindowsPath(w.location.strip()) for w in entry.works}
                if (len(paths) != len(entry.works)
                        or any(p.anchor or not p.name or ".." in p.parts for p in paths)
                        or any(not w.delivery.strip() for w in entry.works)):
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


def history(path: Path, key: Notebook, *, current_client: bool = False) -> list[RecordEntry]:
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
            # Offline imports may replay historical v1 revisions. The running
            # client may only finish the v1 attempt already in this notebook.
            if current_client and e.unit in ids() and e.version == 1 and (
                not previous or previous[-1].entry.brief != e.brief
            ):
                raise HTTPException(409)
            validate(e, previous)
            con.execute("INSERT INTO self_v1(profile,project,unit,revision,payload) VALUES(?,?,?,?,?)",
                        (*pair, e.unit, key.parent+1, e.model_dump_json(exclude_defaults=True)))
        return read()


def self_router(path: Path) -> APIRouter:
    router = APIRouter(prefix="/self")

    @router.post("/blind")
    async def blind(request: Request) -> BlindReading:
        return await run_in_threadpool(read_blind, await request.body())

    @router.post("/spectrum")
    async def spectrum(request: Request, start: float, duration: float) -> BandReport:
        return await run_in_threadpool(measure_bands, await request.body(), start, duration)

    @router.post("/levels")
    async def levels(request: Request, start: float, duration: float) -> LevelReport:
        return await run_in_threadpool(measure_levels, await request.body(), start, duration)

    @router.post("/keys")
    async def keys(request: Request) -> KeyReport:
        return await run_in_threadpool(measure_keys, await request.body())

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

    @router.post("/practice")
    def related(query: course13.Lookup) -> list[course13.Practice]:
        return course13.suggest(course13.kb.DEFAULT,query)

    @router.get("/index")
    def index() -> list[UnitCard]:
        return list(catalog().values())

    @router.get("/unit/{uid}")
    def detail(uid: str) -> Unit:
        if uid not in catalog():
            raise HTTPException(404)
        return catalog()[uid]

    @router.get("/lesson/{uid}")
    def deep(uid: str) -> DeepLesson:
        if uid not in ids() or uid not in catalog():
            raise HTTPException(404)
        return lesson(uid)

    @router.get("/units")
    def units() -> list[Unit]:
        return list(catalog().values())

    @router.post("/read")
    def read(item: Notebook) -> list[RecordEntry]:
        return history(path, item)

    @router.put("/save")
    def save(item: StudyLogWrite) -> list[RecordEntry]:
        return history(path, item, current_client=True)

    return router

def proof(data: bytes, slot: Literal["A", "B", "C"]) -> WaveProof:
    info = inspect_audio(data)
    if info.container not in {"WAV","WAVEX"} or info.seconds > MAX_SOURCE_SECONDS:
        raise ValueError("WAV")
    peak = 0.
    digest = sha256()
    first: int | None = None
    last = frames = 0
    with sf.SoundFile(BytesIO(data)) as src:
        for block in src.blocks(blocksize=65536, dtype="float32"):
            value = float(np.max(np.abs(block)))
            if not np.isfinite(value):
                raise ValueError("Invalid samples")
            peak = max(peak, value)
            digest.update(block.tobytes())
            # Count decoded frames, including any channel. No audibility threshold.
            if value > 0:
                active = np.any(block != 0, axis=1) if block.ndim == 2 else block != 0
                if first is None:
                    first = frames + int(active.argmax())
                last = frames + len(block) - int(active[::-1].argmax())
            frames += len(block)
    if frames != info.frames:
        raise ValueError("Incomplete WAV")
    return WaveProof(slot=slot, peak=peak, rate=info.rate, seconds=info.seconds,
                     digest=digest.hexdigest(), channels=info.channels, subtype=info.subtype,
                     leading_zero=first, trailing_zero=frames-last if first is not None else None)
