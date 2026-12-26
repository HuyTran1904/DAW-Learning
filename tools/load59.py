"""Isolated storage stress test. Deliberately not Candidate data, never exported."""
from __future__ import annotations
from contextlib import closing
import ctypes
import json
import os
from pathlib import Path
import sys
import sqlite3
from time import perf_counter
from typing import Iterator

from .store59 import connect,ingest,logical,check_ready,current,manifest,publish,stream,revoke,data
from .batch57 import local_lines
from .groups59 import plan


def fake(n: int) -> Iterator[dict]:
    # Stable, incompressible identity per row. No natural language.
    for i in range(n):
        yield dict(id=f"load-{i}",previous=None,payload=dict(fixture=True,author="shared" if i<n//2 else f"independent-{i}",
             family="collision" if i in (0,n-1) else f"unique-{i}",proof=i%17!=0,
             pii=i%97==0,block="x"*845))


def rss() -> int:
    if sys.platform=="win32":
        class Stats(ctypes.Structure):
            _fields_=[("cb",ctypes.c_uint32),("faults",ctypes.c_uint32),("peak",ctypes.c_size_t),("other",ctypes.c_size_t*7)]
        stats=Stats()
        stats.cb=ctypes.sizeof(stats)
        if not ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(stats),stats.cb):
            raise OSError("memory counter")
        return stats.peak
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024


def exercise(root: Path,n: int) -> dict:
    full_start=perf_counter()
    root.mkdir()
    raw=root/"fixture.jsonl"
    with raw.open("xb") as f:
        for r in fake(n):
            f.write(data(r)+b"\n")
    if n==62500:
        assert raw.stat().st_size>=57619375
        try:
            local_lines(root,raw.name)
        except ValueError as e:
            assert "invalid sidecar" in str(e)
        else:
            raise AssertionError("old sidecar accepted")
    folder=root/"shards"
    meta=publish(folder,"load",stream(raw),source="fixture")
    assert meta["total"]==n
    resume=root/"resume.sqlite3"
    started=perf_counter()
    with closing(connect(resume,"load")) as db:
        try:
            ingest(db,folder,1)
        except InterruptedError:
            pass
        else:
            raise AssertionError("interruption not exercised")
        try:
            check_ready(db)
        except ValueError:
            pass
        else:
            raise AssertionError("incomplete database accepted")
        first_rows=db.execute("SELECT count(*) FROM active").fetchone()[0]
    resumed=perf_counter()
    with closing(connect(resume,"load")) as db:
        before=db.total_changes
        resumed_rows=ingest(db,folder)["writes"]
        resume_seconds=perf_counter()-resumed
        assert resumed_rows==n-min(n,2000)==n-first_rows
        changes=db.total_changes-before
        elapsed=perf_counter()-started
        assert ingest(db,folder)["writes"]==0
        assert ingest(db,folder)["writes"]==0
        revision=check_ready(db)
        t=perf_counter()
        for _ in range(100):
            assert revision==check_ready(db)
        check_ms=(perf_counter()-t)*10
        rev_start=perf_counter()
        revoke(db,"load-0")
        revoke_ms=(perf_counter()-rev_start)*1000
        assert check_ready(db)!=revision and db.execute("SELECT count(*) FROM revoked").fetchone()==(1,)
        sig=logical(db)
        count=missing=pii=large=collision=0
        for _,_,r in current(db,"load"):
            count+=1
            missing+=not r["proof"]
            pii+=r["pii"]
            large+=r["author"]=="shared"
            collision+=r["family"]=="collision"
        def grouped() -> Iterator[dict]:
            for uid,_,entry in current(db,"load"):
                yield dict(lesson=uid,author=entry["author"],family=entry["family"],project=uid,provenance=uid,
                           task="teaching",references=[],request="control "+uid,proposed_answer="test "+uid)
        start_groups=perf_counter()
        groups,split=plan(grouped())
        group_seconds=perf_counter()-start_groups
        assert groups["largest"]==n//2+1 and len(split)==n and groups["possible"]
        assert split["load-0"]==split[f"load-{n-1}"]
        assert len({split[f"load-{i}"] for i in range(n//2)})==1
        assert (count,missing,pii,large,collision)==(n,(n+16)//17,(n+96)//97,n//2,2)
        with closing(sqlite3.connect(root/"backup.sqlite3")) as backup:
            db.backup(backup)
            with closing(sqlite3.connect(root/"restored.sqlite3")) as restored:
                backup.backup(restored)
                assert restored.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and logical(restored)==sig
    straight_start=perf_counter()
    with closing(connect(root/"straight.sqlite3","load")) as db:
        assert ingest(db,folder)["writes"]==n
        revoke(db,"load-0")
        assert logical(db)==sig
    straight_seconds=perf_counter()-straight_start
    with closing(connect(root/"full.sqlite3","load")) as db:
        pages=db.execute("PRAGMA page_count").fetchone()[0]
        db.execute(f"PRAGMA max_page_count={pages+2}")
        try:
            ingest(db,folder)
        except sqlite3.OperationalError as exc:
            assert exc.sqlite_errorcode==sqlite3.SQLITE_FULL and not db.execute("SELECT 1 FROM active").fetchone()
        else:
            raise AssertionError("SQLite full condition not reached")
    with closing(connect(root/"deny.sqlite3")) as db:
        try:
            ingest(db,folder)
        except PermissionError:
            pass
        else:
            raise AssertionError("fixture scope")
    shard=folder/meta["parts"][0]["name"]
    saved=shard.read_bytes()
    try:
        shard.write_bytes(saved[:-1]+b"!")
        with closing(connect(resume,"load")) as db:
            try:
                ingest(db,folder)
            except ValueError:
                assert logical(db)==sig
            else:
                raise AssertionError("altered shard accepted")
    finally:
        shard.write_bytes(saved)
    return dict(first_rows=first_rows,resumed_rows=resumed_rows,resume_seconds=resume_seconds,
                resumed_per_s=resumed_rows/resume_seconds,first_seconds=resumed-started,
                full_seconds=perf_counter()-full_start,straight_seconds=straight_seconds,revoke_ms=revoke_ms,
                disk_full_blocked=True,tamper_blocked=True,restored=True,rows=n,parts=len(meta["parts"]),bytes=raw.stat().st_size,logical=sig,repeat_writes=0,
                incomplete_blocked=True,scope_blocked=True,peak_process_rss=rss(),elapsed=elapsed,
                rows_per_s=n/elapsed,checkpoint_ms=check_ms,missing=missing,pii=pii,large=large,collision=collision,
                groups=groups,group_seconds=group_seconds,resume_sql_writes=changes,source_passes=4,disk_bytes=sum(p.stat().st_size for p in root.rglob("*") if p.is_file()))


if __name__=="__main__":
    folder=Path(os.environ["DAW_RUN"])
    for n in (1000,10000,50000,62500):
        result=exercise(folder/str(n),n)
        print(json.dumps(result),flush=True)
