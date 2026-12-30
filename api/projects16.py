"""Versioned work in a song notebook. This log never awards a lesson or skill."""
from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Literal, Self

from fastapi import APIRouter, HTTPException
from pydantic import Field, model_validator

from .classroom import Model, migrate
from .selfstudy import WaveProof
from .song38 import Notebook


class ProjectKey(Notebook):
    kind: Literal["beat", "demo", "brief", "free", "paid"]


class WorkAnswer(Model):
    key: str = Field(pattern="^[a-zA-Z0-9_]{1,40}$")
    value: str = Field(max_length=700)


class WorkData(Model):
    stage: int = Field(ge=0, le=5)
    pads: list[Literal[0, 1]] = Field(min_length=4, max_length=4)
    answers: list[WorkAnswer] = Field(max_length=100)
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


class WorkLog(Model):
    key: ProjectKey
    existing: bool
    versions: list[WorkVersion]


def validate_snapshot(kind: str, data: WorkData, takes: set[str]) -> None:
    """Apply identical rules on new saves and archive inspection, in revision order."""
    values = {v.key: v.value.strip() for v in data.answers if v.value.strip()}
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
        if any(k.startswith(prefix) for k in values) and values.get(prefix+"target") not in takes:
            raise ValueError("review must reference a saved comparison in this book")


def has_take(data: WorkData) -> bool:
    notes = {a.key for a in data.answers if a.value.strip()}
    return notes.issuperset({"take", "region", "wins", "cost", "level"})


def inspect_projects(db: sqlite3.Connection) -> int:
    """Verify the version chain of each independent notebook without editing the archive."""
    previous: tuple[str, str, str] | None = None
    takes: set[str] = set()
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
        if (not isinstance(saved, str) or not isinstance(number, int) or number != revision + 1
                or not isinstance(operation, str) or len(operation) != 36):
            raise ValueError("invalid project history")
        data = WorkData.model_validate_json(raw)
        validate_snapshot(key.kind, data, takes)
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
        if isinstance(item, ProjectWrite):
            latest = rows[-1][0] if rows else 0
            body = item.data.model_dump_json()
            if any(row[3] == item.operation for row in rows):
                if rows[-1][2:] != (body, item.operation) or item.revision + 1 != latest:
                    raise HTTPException(409)
            elif item.revision != latest or (not latest and result.existing and not item.linked):
                raise HTTPException(409)
            else:
                takes = {str(v.revision) for v in result.versions if has_take(v.data)}
                try:
                    validate_snapshot(key.kind, item.data, takes)
                except ValueError as exc:
                    raise HTTPException(422, "invalid project state") from exc
                db.execute("""INSERT INTO project_v16(profile,project,kind,revision,operation,data)
                               VALUES(?,?,?,?,?,?)""", (*args, latest + 1, item.operation, body))
                result.existing = True
                saved = db.execute("SELECT saved FROM project_v16 WHERE rowid=last_insert_rowid()").fetchone()
                result.versions.append(WorkVersion(revision=latest+1, saved=saved[0]+"Z", data=item.data))
    return result


def project_router(path: Path) -> APIRouter:
    router = APIRouter(prefix="/projects16")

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
