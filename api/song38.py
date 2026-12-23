"""Local, opt-in song notebooks. Each save appends a self-contained revision."""
from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Literal, Self
from unicodedata import normalize

from fastapi import APIRouter, HTTPException
from pydantic import Field, field_validator, model_validator

from .classroom import Model
from .review import ReviewMetric


class Notebook(Model):
    profile: str = Field(min_length=1, max_length=48)
    project: str = Field(min_length=1, max_length=60)

    @field_validator("profile", "project")
    @classmethod
    def canonical(cls, value: str) -> str:
        key = normalize("NFC", value.strip().casefold())
        if not key or not key.isprintable():
            raise ValueError("empty key")
        return key


class SongReading(Model):
    metric: ReviewMetric
    date: int = Field(gt=0)
    algorithm: Literal["studio-1"]
    stage: int = Field(ge=0, le=9)
    goal: str = Field(max_length=240)

    @model_validator(mode="after")
    def bounded(self) -> Self:
        if len(self.metric.setup) > 256 or len(self.metric.target)!=64:
            raise ValueError("invalid reading")
        return self


class Milestone(Model):
    mark: Literal["new", "read", "tried", "submitted", "checked", "skipped"]
    note: str = Field(max_length=320)
    stale: bool

    @model_validator(mode="after")
    def reason(self) -> Self:
        if self.mark == "skipped" and not self.note.strip():
            raise ValueError("missing reason")
        return self


class Song(Model):
    version: Literal[1]
    style: Literal["rnb", "neo", "pop", "trap", "ballad"]
    seed: Literal["blank", "midi", "voice", "loop"]
    vocal: bool
    key: str = Field(min_length=1, max_length=24)
    bpm: int = Field(ge=30, le=300)
    section: str = Field(min_length=1, max_length=48)
    mood: str = Field(min_length=1, max_length=60)
    cursor: int = Field(ge=0, le=9)
    steps: list[Milestone] = Field(min_length=10, max_length=10)
    readings: list[SongReading] = Field(max_length=48)

    @field_validator("key", "section", "mood")
    @classmethod
    def nonempty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("missing goal")
        return value.strip()


class SongWrite(Notebook):
    revision: int = Field(ge=0)
    operation: str = Field(pattern=r"^[a-f0-9-]{36}$")
    song: Song


class SongRevision(Model):
    revision: int
    saved: str
    song: Song


class SongRead(Notebook):
    revision: int = Field(ge=0)


def revisions(path: Path, item: SongRead | SongWrite) -> SongRevision | None:
    # A sidecar keeps classroom backups and older releases byte-compatible.
    db = path.with_name(path.name + ".songs.sqlite3")
    key = (item.profile, item.project)
    if not db.exists() and isinstance(item, SongRead):
        return None
    with closing(sqlite3.connect(db, timeout=3)) as con, con:
        con.execute("BEGIN IMMEDIATE" if isinstance(item, SongWrite) else "BEGIN")
        con.execute("""CREATE TABLE IF NOT EXISTS songs_v1 (
            profile TEXT, project TEXT, revision INTEGER, operation TEXT, data TEXT,
            saved TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(profile, project, revision),
            UNIQUE(profile, project, operation))""")
        query = "SELECT revision, saved, data FROM songs_v1 WHERE profile=? AND project=?"
        tail = " ORDER BY revision DESC LIMIT 1"
        row = con.execute(query + tail, key).fetchone()
        if isinstance(item, SongRead):
            if item.revision:
                row = con.execute(query + " AND revision=?", (*key, item.revision)).fetchone()
                if row is None:
                    raise HTTPException(404)
        else:
            latest = row[0] if row else 0
            body = item.song.model_dump_json()
            prior = con.execute(query + " AND operation=?", (*key, item.operation)).fetchone()
            if prior:
                if prior != row or prior[2] != body or prior[0] != item.revision + 1:
                    raise HTTPException(409)
            elif latest != item.revision:
                raise HTTPException(409)
            else:
                con.execute("INSERT INTO songs_v1(profile,project,revision,operation,data) VALUES(?,?,?,?,?)",
                            (*key, latest + 1, item.operation, body))
                row = con.execute(query + tail, key).fetchone()
        if row is None:
            return None
        return SongRevision(revision=row[0], saved=row[1]+"Z", song=Song.model_validate_json(row[2]))


def song_router(path: Path) -> APIRouter:
    router = APIRouter()

    @router.post("/songs/read")
    def read(item: SongRead) -> SongRevision | None:
        return revisions(path, item)

    @router.put("/songs")
    def save(item: SongWrite) -> SongRevision:
        result = revisions(path, item)
        assert result is not None
        return result

    return router
