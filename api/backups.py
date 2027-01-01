"""Verify and recover a separate copy. Never replace an open library."""
from contextlib import closing, ExitStack
from io import BytesIO
import os
import json
from zipfile import BadZipFile, ZIP_STORED, ZipFile
from hashlib import sha256
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from uuid import uuid4

from coach.restore import inventory, restore
from .classroom import Draft, Model, Result, Submission
from .studio import Check, Outcome, State


class Count(Model):
    title: str
    count: int


class Snapshot(Model):
    digest: str
    counts: list[Count]
    identifier: str | None
    legacy: bool
    notebook: bool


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

MAIN = "library.sqlite3"
BOOK = MAIN + ".songs.sqlite3"
MANIFEST = "manifest.json"
LIMIT = 128 * 1024**2
FORMAT = "daw-learning-local"
NOTES = {
    "songs_v1": "Phiên bản sáng tác",
    "self_v1": "Lượt lưu tự học",
    "clap_v1": "Bài clap đã lưu",
    "project_v16": "Phiên bản dự án thực hành",
    "foundation_log": "Lượt luyện nền tảng",
    "foundation_piece": "Bài thực hành 16 ô",
    "production_work": "Quyết định và bản sản xuất",
}


def _inspect_book(path: Path) -> list[Count]:
    from .clap68 import ClapState, Book
    from .selfstudy import StudyLog
    from .song38 import Song, Notebook
    from .projects16 import inspect_projects

    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        tables = set()
        for kind, name, sql in db.execute("SELECT type,name,sql FROM sqlite_master"):
            if kind == "index":
                continue
            if kind != "table" or name not in NOTES or not sql.upper().startswith("CREATE TABLE"):
                raise ValueError("Unexpected notebook schema")
            tables.add(name)
        if not tables or db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise ValueError("Corrupt notebook")
        counts = {name: 0 for name in NOTES}
        if "production_work" in tables:
            from .production import inspect_work
            counts["production_work"] = inspect_work(db)
        else:
            del counts["production_work"]
        if "foundation_piece" in tables:
            from .foundation_piece import inspect_pieces
            counts["foundation_piece"] = inspect_pieces(db)
        else:
            del counts["foundation_piece"]
        if "foundation_log" in tables:
            from .foundation_journal import inspect_journal
            counts["foundation_log"] = inspect_journal(db)
        else:
            del counts["foundation_log"]
        for table, column, model in (("songs_v1","data",Song), ("self_v1","payload",StudyLog)):
            if table not in tables:
                continue
            key = "unit" if table == "self_v1" else "operation"
            fields = f"profile,project,revision,saved,{key},{column}"
            for profile, project, revision, saved, ident, data in db.execute(f"SELECT {fields} FROM {table}"):
                Notebook(profile=profile, project=project)
                if not isinstance(saved,str) or not isinstance(revision,int) or revision < 1:
                    raise ValueError("Invalid revision")
                entry = model.model_validate_json(data)
                if isinstance(entry,StudyLog) and ident != entry.unit:
                    raise ValueError("Mismatched lesson")
                counts[table] += 1
        if "project_v16" in tables:
            counts["project_v16"] = inspect_projects(db)
        else:
            # ZIP manifests created before the project log had only three notebook counts.
            del counts["project_v16"]
        if "clap_v1" in tables:
            for profile, project, style, target, body in db.execute(
                "SELECT profile,project,style,target,body FROM clap_v1"
            ):
                Book(profile=profile, project=project, style=style, target=target)
                ClapState.model_validate_json(body)
                counts["clap_v1"] += 1
        return [Count(title=NOTES[key],count=count) for key,count in counts.items()]


def _snapshot(path: Path, root: Path) -> list[str]:
    """Reserve both writers, then use independent readers to include committed WAL pages."""
    with ExitStack() as stack:
        names = []
        for name, src in ((MAIN,path), (BOOK,path.with_name(path.name + ".songs.sqlite3"))):
            if name == BOOK:
                try:
                    src.lstat()
                except FileNotFoundError:
                    break
            if not src.is_file() or src.is_symlink():
                raise ValueError("Invalid library")
            conn = stack.enter_context(closing(sqlite3.connect(src.as_uri()+"?mode=rw",uri=True,timeout=3)))
            conn.execute("BEGIN IMMEDIATE")
            names.append(name)
        for name, src in zip(names,(path,path.with_name(path.name + ".songs.sqlite3"))):
            with closing(sqlite3.connect(src.as_uri()+"?mode=ro",uri=True)) as reader, \
                    closing(sqlite3.connect(root/name)) as dest:
                reader.backup(dest)
                dest.execute("PRAGMA journal_mode=DELETE")
        return names


def _details(root: Path, names: list[str]) -> dict[str, object]:
    counts = inspect(root/MAIN)
    if BOOK in names:
        counts += _inspect_book(root/BOOK)
    files = {}
    for name in names:
        raw = (root/name).read_bytes()
        files[name] = {"size":len(raw),"sha256":sha256(raw).hexdigest()}
    return {"format":FORMAT,"version":1,"files":files,
            "counts":[item.model_dump() for item in counts]}


def backup(path: Path) -> bytes:
    with TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        names = _snapshot(path.absolute(),root)
        if sum((root/name).stat().st_size for name in names) > LIMIT:
            raise ValueError("Backup too large")
        info = _details(root,names)
        out = BytesIO()
        with ZipFile(out,"w",compression=ZIP_STORED) as archive:
            archive.writestr(MANIFEST,json.dumps(info,ensure_ascii=False))
            for name in names:
                archive.write(root/name,name)
        if out.tell() > LIMIT:
            raise ValueError("Backup too large")
        return out.getvalue()


def _read_package(data: bytes, root: Path) -> tuple[list[str], list[Count]]:
    try:
        with ZipFile(BytesIO(data)) as archive:
            names = archive.namelist()
            if names not in ([MANIFEST, MAIN],[MANIFEST, MAIN, BOOK]):
                raise ValueError("Unexpected members")
            if any(i.compress_type != ZIP_STORED or i.flag_bits & 1 or i.compress_size != i.file_size
                   for i in archive.infolist()) or archive.getinfo(MANIFEST).file_size > 65536:
                raise ValueError("Invalid archive")
            for name in names[1:]:
                (root/name).write_bytes(archive.read(name))
            info = json.loads(archive.read(MANIFEST))
    except (BadZipFile, RuntimeError, RecursionError, EOFError) as exc:
        raise ValueError("Invalid archive") from exc
    expected = _details(root,names[1:])
    if info != expected:
        raise ValueError("Manifest mismatch")
    counts = [Count.model_validate(c) for c in info["counts"]]
    return names[1:], counts


def _publish(parent: Path, root: Path, names: list[str]) -> str:
    # Sidecar first. The launcher can discover the new library only after both are ready.
    key = uuid4().hex
    dest = parent / f"recovered-{key}.sqlite3"
    notes = dest.with_name(dest.name + ".songs.sqlite3")
    if BOOK in names:
        os.link(root/BOOK,notes)
    try:
        os.link(root/MAIN,dest)
    except OSError:
        if BOOK in names:
            notes.unlink()
        raise
    return key


def recover(parent: Path, data: bytes, confirm: str) -> Snapshot:
    if not data or len(data)>LIMIT:
        raise ValueError("Invalid size")
    digest = sha256(data).hexdigest()
    if confirm and confirm != digest:
        raise ValueError("Different backup")
    legacy = data.startswith(b"SQLite format 3\x00")
    with TemporaryDirectory(dir=parent if confirm else None) as folder:
        root = Path(folder).resolve()
        if legacy:
            source = root/"legacy.sqlite3"
            source.write_bytes(data)
            counts = inspect(source)
            names = [MAIN]
            if confirm:
                restore(source, root/MAIN)
                if inspect(root/MAIN) != counts:
                    raise ValueError("Restore mismatch")
        else:
            names,counts = _read_package(data,root)
        identifier = _publish(parent,root,names) if confirm else None
        return Snapshot(digest=digest,counts=counts,identifier=identifier,
                        legacy=legacy,notebook=BOOK in names)
