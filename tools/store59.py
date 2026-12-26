"""Streaming local editorial storage. No connection to the student library."""
from __future__ import annotations

from collections import Counter
from contextlib import closing
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
from typing import Iterable, Iterator
from uuid import uuid4

LIMIT=8*1024**2
COUNT=2000
LINE=128*1024
VERSION="6.0"
KINDS={"candidates","rights","decisions","sources","proofs","train","dev","load"}
NAME=re.compile(r"[a-zA-Z0-9_-]{1,100}")


def data(obj: object) -> bytes:
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf8")


def digest(obj: object) -> str:
    return sha256(data(obj)).hexdigest()


def safe(path: Path) -> Path:
    if any(p.is_symlink() or (getattr(p.lstat(),"st_file_attributes",0)&1024 if p.exists() else False)
           for p in [path,*path.parents]) or ".." in path.parts:
        raise ValueError("unexpected link or traversal")
    return path.absolute()


def unique(pairs: list[tuple]) -> dict:
    result=dict(pairs)
    if len(result)!=len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def parse(raw: bytes) -> dict:
    row=json.loads(raw.decode("utf8"),object_pairs_hook=unique)
    if not isinstance(row,dict):
        raise ValueError("expected a record")
    return row


def stream(path: Path) -> Iterator[dict]:
    with safe(path).open("rb") as f:
        while raw:=f.readline(LINE+1):
            if len(raw)>LINE or not raw.endswith(b"\n"):
                raise ValueError("incomplete or oversized JSONL record")
            yield parse(raw)


def publish(folder: Path,kind: str,rows: Iterable[dict],*,source: str="editorial",seed: int=5001) -> dict:
    if kind not in KINDS or not NAME.fullmatch(source):
        raise ValueError("unrecognized collection")
    folder=safe(folder)
    if folder.exists():
        raise FileExistsError
    tmp=folder.with_name("pending-"+uuid4().hex)
    tmp.mkdir(parents=True)
    parts=[]
    def flush(buf: bytearray,n: int) -> None:
        if len(parts)>=4096:
            raise ValueError("start another batch")
        name=f"{len(parts):05}.jsonl"
        with (tmp/name).open("xb") as f:
            f.write(buf)
            f.flush()
            os.fsync(f.fileno())
        parts.append(dict(name=name,sha256=sha256(buf).hexdigest(),bytes=len(buf),lines=n))
    buf=bytearray()
    n=0
    total=0
    for row in rows:
        raw=data(row)+b"\n"
        if len(raw)>LINE:
            raise ValueError("split oversized record")
        if n==COUNT or len(buf)+len(raw)>LIMIT:
            flush(buf,n)
            buf.clear()
            n=0
        buf.extend(raw)
        n+=1
        total+=1
    if not total:
        raise ValueError("empty batch")
    flush(buf,n)
    meta=dict(version=VERSION,source=source,kind=kind,seed=seed,parts=parts,total=total,
              code=sha256(Path(__file__).read_bytes()).hexdigest(),tokenizer=None,tokens=None)
    meta["digest"]=digest(meta)
    with (tmp/"manifest.json").open("xb") as f:
        f.write(data(meta))
        f.flush()
        os.fsync(f.fileno())
    tmp.rename(folder)
    return meta


def manifest(folder: Path) -> dict:
    path=safe(folder/"manifest.json")
    if path.stat().st_size>LIMIT:
        raise ValueError("manifest too large")
    meta=parse(path.read_bytes())
    checksum=meta.pop("digest")
    if (digest(meta)!=checksum or meta["version"]!=VERSION or meta["kind"] not in KINDS
            or not NAME.fullmatch(meta["source"]) or not 1<=len(meta["parts"])<=4096
            or meta["total"]!=sum(p["lines"] for p in meta["parts"])):
        raise ValueError("invalid manifest")
    expected={"manifest.json"}
    for i,p in enumerate(meta["parts"]):
        if (p["name"]!=f"{i:05}.jsonl" or not 1<=p["lines"]<=COUNT or not 1<=p["bytes"]<=LIMIT
                or not re.fullmatch("[0-9a-f]{64}",p["sha256"])):
            raise ValueError("invalid part metadata")
        expected.add(p["name"])
    if {p.name for p in folder.iterdir()}!=expected:
        raise ValueError("missing or extra part")
    return dict(meta,digest=checksum)


def part(folder: Path,p: dict) -> Iterator[dict]:
    path=safe(folder/p["name"])
    if path.stat().st_size!=p["bytes"]:
        raise ValueError("part length mismatch")
    with path.open("rb") as f:
        buf=f.read(LIMIT+1)
    if len(buf)!=p["bytes"] or sha256(buf).hexdigest()!=p["sha256"] or buf.count(b"\n")!=p["lines"] or not buf.endswith(b"\n"):
        raise ValueError("part checksum mismatch")
    for raw in buf.split(b"\n")[:-1]:
        if len(raw)>=LINE:
            raise ValueError("line too large")
        yield parse(raw)


def records(folder: Path,kind: str) -> Iterator[dict]:
    meta=manifest(folder)
    if meta["kind"]!=kind:
        raise ValueError("wrong collection")
    for p in meta["parts"]:
        yield from part(folder,p)


def connect(path: Path,kind: str="editorial") -> sqlite3.Connection:
    path=safe(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=3)
    db.execute("PRAGMA synchronous=FULL")
    db.execute("PRAGMA cache_size=-8192")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS scope(id INTEGER PRIMARY KEY CHECK(id=1), kind TEXT);
        CREATE TABLE IF NOT EXISTS import_log(batch TEXT, num INTEGER, hash TEXT, PRIMARY KEY(batch,num));
        CREATE TABLE IF NOT EXISTS collection(batch TEXT PRIMARY KEY,kind TEXT,done INTEGER,manifest BLOB);
        CREATE TABLE IF NOT EXISTS history(kind TEXT,id TEXT,revision TEXT,body BLOB,batch TEXT,PRIMARY KEY(kind,id,revision));
        CREATE TABLE IF NOT EXISTS active(kind TEXT,id TEXT,revision TEXT,PRIMARY KEY(kind,id));
        CREATE TABLE IF NOT EXISTS revoked(id TEXT PRIMARY KEY,day TEXT);
        CREATE TABLE IF NOT EXISTS generation(id INTEGER PRIMARY KEY CHECK(id=1), value INTEGER);
        INSERT OR IGNORE INTO generation VALUES(1,0);
    """)
    with db:
        db.execute("INSERT OR IGNORE INTO scope VALUES(1,?)",(kind,))
    if db.execute("SELECT kind FROM scope").fetchone()!=(kind,):
        db.close()
        raise PermissionError("separate stress and editorial storage")
    return db


def check_ready(db: sqlite3.Connection) -> int:
    if db.execute("SELECT 1 FROM collection WHERE done=0 LIMIT 1").fetchone():
        raise ValueError("resume or restore incomplete batch")
    return db.execute("SELECT value FROM generation").fetchone()[0]


def revoke(db: sqlite3.Connection,uid: str) -> None:
    if not NAME.fullmatch(uid):
        raise ValueError("invalid withdrawal")
    with db:
        if db.execute("INSERT OR IGNORE INTO revoked VALUES(?,?)",(uid,date.today().isoformat())).rowcount:
            db.execute("UPDATE generation SET value=value+1")


def ingest(db: sqlite3.Connection,folder: Path,stop: int|None=None) -> dict:
    meta=manifest(folder)
    key,kind=meta["digest"],meta["kind"]
    scope=db.execute("SELECT kind FROM scope").fetchone()[0]
    if kind in {"train","dev"} or (kind=="load")!=(scope=="load"):
        raise PermissionError("wrong scope")
    with db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM collection WHERE done=0 AND batch<>?",(key,)).fetchone():
            raise ValueError("different incomplete batch")
        db.execute("INSERT OR IGNORE INTO collection VALUES(?,?,0,?)",(key,kind,data(meta)))
    writes=0
    for i,p in enumerate(meta["parts"]):
        with db:
            db.execute("BEGIN IMMEDIATE")
            done=db.execute("SELECT hash FROM import_log WHERE batch=? AND num=?",(key,i)).fetchone()
            count=0
            for row in part(folder,p):
                if done:
                    if done!=(p["sha256"],):
                        raise ValueError("bad checkpoint")
                    continue
                uid=row["id"]
                if not NAME.fullmatch(uid) or set(row)!={"id","payload","previous"} or not isinstance(row["payload"],dict):
                    raise ValueError("expected id, payload and previous")
                raw=data(row["payload"])
                revision=sha256(raw).hexdigest()
                prev=db.execute("SELECT revision FROM active WHERE kind=? AND id=?",(kind,uid)).fetchone()
                if prev==(revision,):
                    continue
                if row["previous"]!=(prev[0] if prev else None):
                    raise ValueError("conflicting version")
                db.execute("INSERT INTO history VALUES(?,?,?,?,?)",(kind,uid,revision,raw,key))
                db.execute("INSERT OR REPLACE INTO active VALUES(?,?,?)",(kind,uid,revision))
                count+=1
            if not done:
                db.execute("INSERT INTO import_log VALUES(?,?,?)",(key,i,p["sha256"]))
                if count:
                    db.execute("UPDATE generation SET value=value+1")
                writes+=count
        if stop and i+1==stop:
            raise InterruptedError("checkpoint committed")
    with db:
        if manifest(folder)!=meta:
            raise ValueError("changed manifest")
        db.execute("UPDATE collection SET done=1 WHERE batch=? AND done=0",(key,))
    return dict(batch=key,rows=meta["total"],writes=writes,parts=len(meta["parts"]))


def current(db: sqlite3.Connection,kind: str) -> Iterator[tuple[str,str,dict]]:
    check_ready(db)
    sql="""SELECT a.id,a.revision,h.body FROM active a LEFT JOIN history h USING(kind,id,revision)
           WHERE a.kind=? ORDER BY a.id"""
    for uid,version,raw in db.execute(sql,(kind,)):
        if not raw or sha256(raw).hexdigest()!=version:
            raise ValueError("damaged record")
        yield uid,version,parse(raw)


def logical(db: sqlite3.Connection) -> str:
    check_ready(db)
    h=sha256()
    for row in db.execute("SELECT * FROM active ORDER BY kind,id"):
        h.update(data(row))
    for row in db.execute("SELECT id FROM revoked ORDER BY id"):
        h.update(data(row))
    return h.hexdigest()
