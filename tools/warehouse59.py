"""Local editorial batch CLI. Only aggregate information is written to stdout."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from typing import Iterator

from coach import knowledge as kb
from .batch57 import Example,clean_example,incoming,local_lines
from .groups59 import plan
from .store59 import (NAME,check_ready,connect,current,digest,ingest,logical,manifest,parse,publish,
                      records,revoke,safe,stream)

ROOT=Path(".corpus6")


def envelope(row: dict) -> dict:
    return dict(id=row["key"],previous=None,payload=row)


def legacy(folder: Path) -> Iterator[dict]:
    from .train5 import audit
    report=audit(safe(folder))
    # audit verifies the original index, record and queue manifest before migration.
    rows=json.loads(safe(folder/"queue.json").read_text("utf8"))
    rows.extend(incoming(folder))
    if len(rows)!=report["rows"] or kb.digest(rows)!=report["source_digest"]:
        raise ValueError("changed legacy source")
    for row in rows:
        yield envelope(row)


def migrate(db: sqlite3.Connection,folder: Path,target: Path) -> dict:
    """Read old data in place, publish independent copies. Rollback leaves v5 untouched."""
    if not target.exists():
        publish(target,"candidates",legacy(folder),source="legacy-53")
    else:
        for a,b in zip(records(target,"candidates"),legacy(folder),strict=True):
            if a!=b:
                raise ValueError("migration input changed")
    sidecars={}
    for kind in ("rights","decisions"):
        raw=local_lines(folder,kind+".jsonl")
        if raw:
            rows=[parse(x.encode()) for x in raw]
            path=target.with_name(target.name+"-"+kind)
            expected=[dict(id=digest(r),previous=None,payload=r) for r in rows]
            if not path.exists():
                publish(path,kind,expected,source="legacy-53")
            if list(records(path,kind))!=expected:
                raise ValueError("old sidecar changed")
            sidecars[kind]=ingest(db,path)
    return dict(migration=ingest(db,target),sidecars=sidecars,source_preserved=True)


def examples(db: sqlite3.Connection,states: Counter|None=None) -> Iterator[dict]:
    seen=set()
    for uid,revision,row in current(db,"candidates"):
        candidate=row.get("candidate")
        state=row["state"]
        if uid!=row["key"]:
            raise ValueError("mismatched identity")
        if state=="quarantine":
            if not candidate or kb.digest(candidate)!=row["digest"]:
                raise ValueError("changed source")
            item=Example.model_validate(candidate)
            if item.lesson!=uid or not clean_example(item):
                state="invalid"
            elif (item.request,item.goal) in seen:
                state="duplicate"
            else:
                seen.add((item.request,item.goal))
                yield dict(item.model_dump(),record_digest=revision,candidate_digest=row["digest"])
                state="pending"
        if states is not None:
            states[state]+=1


def inventory(db: sqlite3.Connection) -> dict:
    states=Counter()
    authors=Counter()
    genres=Counter()
    def summary() -> Iterator[dict]:
        for x in examples(db,states):
            authors[x["author"]]+=1
            genres[x["genre"]]+=1
            yield x
    feasibility,_=plan(summary())
    return dict(fingerprint=logical(db),states=states,authors=len(authors),genres=genres,
                feasibility=feasibility,revoked=db.execute("SELECT count(*) FROM revoked").fetchone()[0],
                scope="pre-review",exported=False)


def validate(db: sqlite3.Connection) -> dict:
    if db.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]:
        raise ValueError("corrupt db")
    check_ready(db)
    for key,blob in db.execute("SELECT batch,manifest FROM collection"):
        m=parse(blob)
        if m.pop("digest")!=key or digest(m)!=key:
            raise ValueError("manifest changed")
        checks=db.execute("SELECT num,hash FROM import_log WHERE batch=? ORDER BY num",(key,)).fetchall()
        if checks!=[(i,p["sha256"]) for i,p in enumerate(m["parts"])]:
            raise ValueError("missing checkpoint")
    for h,body in db.execute("SELECT revision,body FROM history"):
        if sha256(body).hexdigest()!=h:
            raise ValueError("tampered history")
    return dict(fingerprint=logical(db),version=check_ready(db))


def backup(db: sqlite3.Connection,path: Path) -> dict:
    if safe(path).exists():
        raise FileExistsError
    tmp=path.with_suffix(".pending")
    with safe(tmp).open("xb"):
        pass
    with closing(sqlite3.connect(tmp)) as copy:
        db.backup(copy)
        result=validate(copy)
    if result!=validate(db):
        raise ValueError("changed snapshot")
    tmp.rename(path)
    return result


def main() -> int:
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("operation",choices=["migrate","split","import","inventory","check","backup","restore","revoke"])
    cli.add_argument("--db",default="editorial")
    cli.add_argument("--batch",default="legacy")
    cli.add_argument("--review",type=Path)
    cli.add_argument("--kind",default="candidates",choices=["candidates","rights","decisions","sources","proofs"])
    args=cli.parse_args()
    if not NAME.fullmatch(args.db) or not NAME.fullmatch(args.batch):
        raise ValueError("invalid name")
    root=safe(ROOT)
    path=root/(args.db+".sqlite3")
    target=root/args.batch
    if args.operation=="split":
        result=publish(target,args.kind,stream(root/(args.batch+".jsonl")))
        print(json.dumps(dict(total=result["total"],digest=result["digest"],parts=len(result["parts"]))))
        return 0
    if args.operation not in ("migrate","import") and not safe(path).is_file():
        raise FileNotFoundError
    with closing(connect(path)) as db:
        if args.operation=="migrate":
            if not args.review:
                raise ValueError("provide isolated review directory")
            report=migrate(db,args.review,target)
        elif args.operation=="import":
            if manifest(target)["kind"]!=args.kind:
                raise ValueError("wrong kind")
            report=ingest(db,target)
        elif args.operation=="inventory":
            report=inventory(db)
        elif args.operation=="check":
            report=validate(db)
        elif args.operation=="revoke":
            revoke(db,args.batch)
            report=validate(db)
        else:
            if args.operation=="restore" and args.db=="editorial":
                raise ValueError("restore a backup into a new db first")
            report=backup(db,root/(args.batch+".sqlite3"))
    print(json.dumps(report,ensure_ascii=False))
    return 0


if __name__=="__main__":
    try:
        raise SystemExit(main())
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error) as e:
        print(json.dumps(dict(status="FAIL",error=type(e).__name__)))
        raise SystemExit(1)
