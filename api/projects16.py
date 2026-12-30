"""Versioned work in a song notebook. This log never awards a lesson or skill."""
from contextlib import closing
from pathlib import Path
import sqlite3
import re
from typing import Literal, Self

from fastapi import APIRouter, HTTPException, Request
from .mix_coach import TeacherTicket15
from pydantic import Field, model_validator

from .classroom import Model, migrate
from .selfstudy import WaveProof
from .song38 import Notebook
from .project_coach import PracticeGuide, PracticeMemory, PracticePreview, practice_memory, guide, validate_turn


class ProjectKey(Notebook):
    kind: Literal["beat", "demo", "brief", "free", "paid"]


class WorkAnswer(Model):
    key: str = Field(pattern="^[a-zA-Z0-9_]{1,40}$")
    value: str = Field(max_length=700)


class WorkData(Model):
    stage: int = Field(ge=0, le=5)
    pads: list[Literal[0, 1]] = Field(min_length=4, max_length=4)
    answers: list[WorkAnswer] = Field(max_length=144)
    waves: list[WaveProof] = Field(max_length=3)

    @model_validator(mode="after")
    def unique(self) -> Self:
        if (len({a.key for a in self.answers}) != len(self.answers)
                or len({w.digest for w in self.waves}) != len(self.waves)
                or len({w.slot for w in self.waves}) != len(self.waves)):
            raise ValueError("duplicate evidence")
        return self


class ProjectWrite(ProjectKey):
    revision: int = Field(ge=0)
    operation: str = Field(pattern=r"^[a-f0-9-]{36}$")
    linked: bool
    data: WorkData


class WorkVersion(Model):
    revision: int
    saved: str
    data: WorkData


class PracticeQuery(ProjectKey):
    revision: int = Field(ge=0)
    data: WorkData


class WorkLog(Model):
    key: ProjectKey
    existing: bool
    versions: list[WorkVersion]
    practice: PracticeMemory | None = None


def marker(value: str) -> int:
    match = re.fullmatch(r"([0-9]{1,3}):([0-5][0-9])", value.strip())
    return int(match[1])*60 + int(match[2]) if match else -1


def fields(data: WorkData | None) -> dict[str, str]:
    return {v.key: v.value.strip() for v in data.answers if v.value.strip()} if data else {}


def evidence(kind: str, data: WorkData, ref: str) -> tuple[object, ...]:
    """The referenced immutable row owns the files, offsets and choice. Prose is editable."""
    v = fields(data)
    files = {w.slot: w for w in data.waves}
    if kind not in {"demo", "brief"} or not {"A", "B"} <= files.keys():
        raise ValueError("missing comparison")
    if ref == "refAB":
        choice = v.get("take" if kind == "brief" else "choice")
        points = [marker(v.get("region" if kind == "brief" else "marker", ""))]
        if choice not in {"Giữ A", "Giữ B", "Không phân biệt được", "Chưa phân biệt được"} or (
            not has_take(data) if kind == "brief" else not {"why","change","tradeoff"} <= v.keys()
        ):
            raise ValueError("missing A/B observation")
        slots = "AB"
        base = ""
    else:
        base = v.get("refAB", "")
        choice = v.get("after")
        if (kind != "brief" or not base or "C" not in files or v.get("take") not in {"Giữ A","Giữ B"}
                or choice not in {"Giữ bản C", "Quay lại " + v["take"][-1]}
                or not {"versionC","changeC","resultC","side","why"} <= v.keys()):
            raise ValueError("missing C observation")
        slots = v["take"][-1]+"C"
        points = [marker(v.get(k, "")) for k in ("changed","control")]
        if points[0] == points[1]:
            raise ValueError("duplicate marker")
    width = v.get("lengthAB" if ref == "refAB" else "lengthC", "4")
    if width not in {str(i) for i in range(1, 21)}:
        raise ValueError("invalid region")
    signature: list[object] = [choice,base,width]
    for slot in slots:
        wave = files[slot]
        if not 60 <= wave.seconds <= 90 or wave.peak <= 0:
            raise ValueError("outside exercise")
        signature.extend((slot,wave.digest,wave.seconds,wave.rate,wave.channels))
    for i, start in enumerate(points):
        offset = ("offsetB" if ref == "refAB" else ("offsetC","offsetControl")[i])
        other = marker(v[offset]) if offset in v else start
        if not (0 <= start < files[slots[0]].seconds and 0 <= other < files[slots[1]].seconds):
            raise ValueError("outside file")
        signature.extend((start,other))
    if len(points) == 2 and signature[-1] == signature[-3]:
        raise ValueError("duplicate C marker")
    return tuple(signature)


PACK_FIELDS = ("finalSlot", "finalRevision", "finalDigest", "vocal", "instrumental",
               "vocalFile", "instrumentalFile", "vocalTest", "instrumentalTest",
               "stemPlan", "material", "after")


def delivery_signature(v: dict[str, str]) -> tuple[str, ...]:
    keys = PACK_FIELDS + (("stems", "stemTest") if v.get("stemPlan") == "Có hẹn" else ())
    return tuple(v.get(k, "") for k in keys)


def validate_delivery(kind: str, data: WorkData, past: list[WorkData]) -> None:
    v = fields(data)
    slot = v.get("finalSlot")
    if not slot:
        if "finalRevision" in v or "finalDigest" in v:
            raise ValueError("orphaned handoff")
        return
    if kind != "brief" or slot not in ("A", "B", "C"):
        raise ValueError("invalid handoff")
    ref = v.get("finalRevision", "")
    if not re.fullmatch("[1-9][0-9]{0,9}", ref) or int(ref) > len(past):
        raise ValueError("save the source first")
    source = past[int(ref)-1]
    source_values = fields(source)
    if not has_take(source) or (slot == "C" and not source_values.get("versionC")):
        raise ValueError("unavailable delivery")
    def wave(row: WorkData) -> WaveProof | None:
        return next((w for w in row.waves if w.slot == slot), None)
    original, current = wave(source), wave(data)
    if original != current or v.get("finalDigest") != (original.digest if original else None):
        raise ValueError("wrong delivery audio")
    if "refPack" not in v:
        return
    expected = {"Giữ bản C": "C", "Quay lại A": "A", "Quay lại B": "B"}.get(v.get("after", ""))
    if expected != slot and "deliveryReason" not in v:
        raise ValueError("explain choice")
    if (not {"vocal", "instrumental", "source", "credit"} <= v.keys()
            or v["vocal"].lower() == v["instrumental"].lower()
            or v.get("material") not in ("Tự thu", "Giọng được phép dùng")
            or v.get("vocalTest") != "Mở được" or v.get("instrumentalTest") != "Mở được"
            or (v.get("vocalFile") and v["vocalFile"] == v.get("instrumentalFile"))
            or v.get("stemPlan") not in ("Có hẹn", "Không hẹn")
            or (v["stemPlan"] == "Có hẹn" and ("stems" not in v or v.get("stemTest") != "Mở được"))
            or (current and (not 60 <= current.seconds <= 90 or current.peak <= 0))):
        raise ValueError("incomplete delivery")
    prior = fields(past[-1])
    if v["refPack"] != str(len(past)+1) and (
        prior.get("refPack") != v["refPack"] or delivery_signature(v) != delivery_signature(prior)
    ):
        raise ValueError("stale delivery check")


def validate_snapshot(kind: str, data: WorkData, takes: set[str], number: int,
                      past: list[WorkData], *, writing: bool = False) -> None:
    """Apply identical rules on new saves and archive inspection, in revision order."""
    values = fields(data)
    previous = past[-1] if past else None
    old = fields(previous)
    validate_delivery(kind, data, past)
    validate_turn(kind,data,past)
    for ref in ("refAB","refC"):
        if ref in values:
            signature = evidence(kind,data,ref)
            if values[ref] != str(number) and (
                previous is None or values[ref] != old.get(ref) or signature != evidence(kind,previous,ref)
            ):
                raise ValueError("stale reference")
            if ref == "refC" and int(values["refAB"]) >= number:
                raise ValueError("save reference first")
    if "refPack" in values and "finalSlot" not in values and (
        values["refPack"] != values.get("refC") or values.get("after") != "Giữ bản C"
        or values.get("vocalTest") != "Mở được" or values.get("instrumentalTest") != "Mở được"
        or (values.get("vocalFile") and values["vocalFile"] == values.get("instrumentalFile"))
    ):
        raise ValueError("delivery does not match C")
    for name in ("vocalFile","instrumentalFile"):
        if name in values and not re.fullmatch("[a-f0-9]{64}", values[name]):
            raise ValueError("invalid file id")
    if data.stage > {"brief": 5, "demo": 4}.get(kind, 0):
        raise ValueError("invalid stage")
    if "paid" in values and kind != "paid":
        raise ValueError("not a paid engagement")
    if kind != "brief":
        return
    if not takes and (values.keys() & {"scope", "ask", "extra", "decision", "after", "versionC"}
                      or any(w.slot == "C" for w in data.waves)):
        raise ValueError("save the comparison first")
    for prefix in ("r1_", "r2_"):
        target = prefix+"target"
        # v16 allowed a new sheet without an intervening empty save.
        # Keep such histories readable, but disallow retargeting on new writes.
        linked = any(ref in row for ref in ("refAB", "refC") for row in (old, values))
        if (writing or linked) and old.get(target) and values.get(target) not in (None, old[target]) and any(
            k.startswith(prefix) and k != target for k in values
        ):
            raise ValueError("clear old sheet before rating a new version")
        if any(k.startswith(prefix) for k in values) and values.get(prefix+"target") not in takes:
            raise ValueError("review must reference a saved comparison in this book")


def has_take(data: WorkData) -> bool:
    notes = {a.key for a in data.answers if a.value.strip()}
    return notes.issuperset({"take", "region", "wins", "cost", "level"})


def inspect_projects(db: sqlite3.Connection) -> int:
    """Verify the version chain of each independent notebook without editing the archive."""
    previous: tuple[str, str, str] | None = None
    takes: set[str] = set()
    past: list[WorkData] = []
    count = revision = 0
    for profile, project, kind, number, saved, raw, operation in db.execute(
        """SELECT profile,project,kind,revision,saved,data,operation FROM project_v16
           ORDER BY profile,project,kind,revision"""
    ):
        key = ProjectKey(profile=profile, project=project, kind=kind)
        current = (key.profile, key.project, key.kind)
        if previous != current:
            previous, revision = current, 0
            takes.clear()
            past.clear()
        if (not isinstance(saved, str) or not isinstance(number, int) or number != revision + 1
                or not isinstance(operation, str) or len(operation) != 36):
            raise ValueError("invalid project history")
        data = WorkData.model_validate_json(raw)
        validate_snapshot(key.kind, data, takes, number, past)
        past.append(data)
        if has_take(data):
            takes.add(str(number))
        revision = number
        count += 1
    return count


def project(path: Path, item: ProjectKey) -> WorkLog:
    side = path.with_name(path.name + ".songs.sqlite3")
    key = ProjectKey(profile=item.profile, project=item.project, kind=item.kind)
    book = (key.profile, key.project)
    args = (*book, key.kind)
    result = WorkLog(key=key, versions=[], existing=False)
    writing = isinstance(item, ProjectWrite)
    if not writing and not side.exists():
        return result
    with closing(sqlite3.connect(side, timeout=3)) as db, db:
        db.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table in ("self_v1", "songs_v1", "project_v16"):
            if table in tables and db.execute(
                f"SELECT 1 FROM {table} WHERE profile=? AND project=? LIMIT 1", book
            ).fetchone():
                result.existing = True
                break
        if not writing and "project_v16" not in tables:
            return result
        if writing:
            db.execute("""CREATE TABLE IF NOT EXISTS project_v16 (
                profile TEXT NOT NULL, project TEXT NOT NULL, kind TEXT NOT NULL,
                revision INTEGER NOT NULL, operation TEXT NOT NULL, data TEXT NOT NULL,
                saved TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(profile,project,kind,revision),
                UNIQUE(profile,project,kind,operation))""")
        query = """SELECT revision,saved,data,operation FROM project_v16
                   WHERE profile=? AND project=? AND kind=? ORDER BY revision"""
        rows = db.execute(query, args).fetchall()
        result.versions = [WorkVersion(revision=n, saved=s+"Z", data=WorkData.model_validate_json(d))
                           for n, s, d, _ in rows]
        takes: set[str] = set()
        past: list[WorkData] = []
        for number, version in enumerate(result.versions, 1):
            if version.revision != number:
                raise ValueError("invalid revision")
            validate_snapshot(key.kind, version.data, takes, number, past)
            past.append(version.data)
            if has_take(version.data):
                takes.add(str(number))
        if isinstance(item, ProjectWrite):
            latest = rows[-1][0] if rows else 0
            body = item.data.model_dump_json()
            if any(row[3] == item.operation for row in rows):
                if rows[-1][2:] != (body, item.operation) or item.revision + 1 != latest:
                    raise HTTPException(409)
            elif item.revision != latest or (not latest and result.existing and not item.linked):
                raise HTTPException(409)
            else:
                try:
                    validate_snapshot(key.kind, item.data, takes, latest+1, past, writing=True)
                except ValueError as exc:
                    raise HTTPException(422, "invalid project state") from exc
                db.execute("""INSERT INTO project_v16(profile,project,kind,revision,operation,data)
                               VALUES(?,?,?,?,?,?)""", (*args, latest + 1, item.operation, body))
                result.existing = True
                saved = db.execute("SELECT saved FROM project_v16 WHERE rowid=last_insert_rowid()").fetchone()
                result.versions.append(WorkVersion(revision=latest+1, saved=saved[0]+"Z", data=item.data))
    result.practice=practice_memory(key.kind,result.versions)
    return result


def project_router(path: Path) -> APIRouter:
    router = APIRouter(prefix="/projects16")

    @router.post("/preview")
    def preview(item: PracticePreview, request: Request) -> TeacherTicket15:
        import time
        from .teacher15 import Pending, register
        if request.headers.get("x-teacher15")!="preview" or not request.headers.get("x-study15"):
            raise HTTPException(422)
        ticket=register(request, Pending(item.packet(),"",(),time.monotonic()+600))
        if not ticket:
            raise HTTPException(409)
        return ticket

    @router.post("/guide")
    def practice(item: PracticeQuery) -> PracticeGuide:
        return guide(item.kind,item.data,item.revision)

    @router.post("/read")
    def read(item: ProjectKey) -> WorkLog:
        return project(path, item)

    @router.post("/save")
    def save(item: ProjectWrite) -> WorkLog:
        # Direct API clients can save before /home has initialized the base DB.
        # A notebook alone cannot be exported as a recoverable two-file ZIP.
        if not path.exists():
            migrate(path)
        return project(path, item)

    return router
