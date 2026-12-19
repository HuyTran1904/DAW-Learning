"""Verify and recover a separate copy. Never replace an open library."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from uuid import uuid4

from coach.restore import checked_backup, inventory, restore
from .classroom import Draft, Model, Result, Submission
from .studio import Check, Outcome, State


class Count(Model):
    title: str
    count: int


class Snapshot(Model):
    digest: str
    counts: list[Count]
    identifier: str | None


def inspect(path: Path) -> list[Count]:
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        if db.execute("""SELECT 1 FROM sqlite_master WHERE type IN ('trigger','view')
                       OR upper(sql) LIKE 'CREATE VIRTUAL TABLE%'""").fetchone():
            raise ValueError
        counts=inventory(db)
        tables={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table,label in (("classroom_attempts","Lượt nộp"),("classroom_drafts","Bản nháp"),
                            ("classroom_practice","Lượt thực hành"),("studio_drafts","Dự án DAW"),
                            ("classroom_schedule","Lịch thực hành")):
            if table in tables:
                counts[label]=db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        if "daily_eq_v1" in tables:
            counts["Lượt EQ đã chấm"] = db.execute(
                "SELECT count(*) FROM daily_eq_v1 WHERE guess IN ('A','B')"
            ).fetchone()[0]
        if "classroom_xp" in tables:
            counts["XP"]=db.execute("SELECT coalesce(sum(xp),0) FROM classroom_xp").fetchone()[0]
        if "classroom_drafts" in tables:
            for raw, in db.execute("SELECT payload FROM classroom_drafts"):
                Draft.model_validate_json(raw)
        if "studio_drafts" in tables:
            for raw, in db.execute("SELECT payload FROM studio_drafts"):
                State.model_validate_json(raw)
        if "classroom_attempts" in tables:
            for data,result in db.execute("SELECT payload,result FROM classroom_attempts"):
                if '"state":' in data:
                    Check.model_validate_json(data)
                    Outcome.model_validate_json(result)
                else:
                    Submission.model_validate_json(data)
                    Result.model_validate_json(result)
        return [Count(title=k,count=v) for k,v in counts.items()]


def recover(parent: Path,data: bytes,confirm: str) -> Snapshot:
    if not data.startswith(b"SQLite format 3\x00"):
        raise ValueError
    digest=sha256(data).hexdigest()
    with TemporaryDirectory() as folder:
        source=Path(folder).resolve()/"upload.sqlite3"
        source.write_bytes(data)
        counts=inspect(source)
        name=None
        if confirm:
            if confirm!=digest:
                raise ValueError
            target=source.with_name("recovered.sqlite3")
            restore(source,target)
            if inspect(target)!=counts:
                raise ValueError
            name=uuid4().hex
            dest=parent/("recovered-"+name+".sqlite3")
            with dest.open("xb") as out:
                out.write(target.read_bytes())
        return Snapshot(digest=digest,counts=counts,identifier=name)


def backup(path: Path) -> bytes:
    data,_=checked_backup(path)
    recover(path.parent,data,"")
    return data
