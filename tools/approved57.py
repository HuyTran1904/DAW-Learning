"""Revalidate a frozen local export in the app environment. Never emit test rows."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess


def load_approved(folder: Path) -> tuple[str,dict]:
    """The ML environment has no dependency on the app, browser or SQLite modules."""
    py=Path(".venv/Scripts/python.exe" if os.name=="nt" else ".venv/bin/python")
    child=subprocess.run([str(py),"-m","tools.approved57",str(folder)],stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL,timeout=60,env=dict(os.environ,PYTHONUTF8="1"))
    if child.returncode:
        raise PermissionError("no approved training data")
    value=json.loads(child.stdout)
    return value["freeze"],value["data"]


def valid_generation(folder: Path,freeze: str) -> bool:
    """Lightweight check before each update. A full review is still required to save."""
    from contextlib import closing
    from datetime import date
    import sqlite3
    from .store59 import check_ready,digest,parse,safe
    batch=safe(folder)
    if batch.parent.parent!=Path(".local-grading/road40/6.1").resolve():
        return load_approved(folder)[0]==freeze
    meta=parse(safe(batch/"snapshot.json").read_bytes())
    if (digest(meta)!=freeze or date.fromisoformat(meta["permission_expiry"])<=date.today()
            or meta.get("revocations")!=revocation_digest()):
        return False
    path=safe(Path(".corpus6/editorial.sqlite3"))
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        return check_ready(db)==meta["generation"]


def revoked_sources() -> list[str]:
    from .store59 import safe
    app=Path(".local-grading/coach-3/index")
    revoked=set()
    for root in {app,Path(os.environ.get("DAW_KB",app))}:
        path=safe(root/"revoked.json")
        if path.exists():
            ids=json.loads(path.read_bytes())
            if not isinstance(ids,list) or any(not isinstance(k,str) for k in ids):
                raise ValueError("invalid revocations")
            revoked.update(ids)
    return sorted(revoked)


def revocation_digest() -> str:
    from .store59 import digest
    return digest(revoked_sources())


def validated_snapshot(folder: Path) -> dict:
    """Bind each train/dev record to the current grant, split and exact projected payload."""
    from contextlib import closing
    import sqlite3
    from .batch57 import project,Example
    from .freeze61 import assess
    from .warehouse59 import ROOT,examples
    from .store59 import digest,manifest,parse,records,safe,check_ready

    batch=safe(folder)
    if (batch.name!="local" or batch.parent.parent!=Path(".local-grading/road40/6.1").resolve()
            or {p.name for p in batch.iterdir()}!={"train","dev","snapshot.json"}):
        raise ValueError("invalid snapshot")
    source=safe(ROOT/"editorial.sqlite3")
    meta=parse(safe(batch/"snapshot.json").read_bytes())
    with closing(sqlite3.connect(source.as_uri()+"?mode=ro",uri=True)) as db:
        report,splits=assess(db,ROOT/"proofs")
        if report["status"]!="READY_LOCAL":
            raise PermissionError("no longer approved")
        parts={s:manifest(batch/s)["digest"] for s in ("train","dev")}
        if meta!=dict(report,schema="7.8",parts=parts,assignment_digest=digest(splits),seed=5001):
            raise PermissionError("snapshot is stale")
        from .snapshot78 import validate_rows
        from datetime import date as day
        validate_rows(batch,meta,splits,day.today())
        output={}
        for split in parts:
            rows=records(batch/split,split)
            output[split]=[]
            for item in examples(db):
                if splits.get(item["lesson"])!=split:
                    continue
                payload=project(Example.model_validate({k:v for k,v in item.items() if k in Example.model_fields}))
                if next(rows,None)!=dict(id=item["lesson"],digest=item["candidate_digest"],payload=payload):
                    raise ValueError("modified training data")
                output[split].append(payload)
            if next(rows,None) is not None or len(output[split])!=report["split"][split]:
                raise ValueError("changed split")
        if check_ready(db)!=report["generation"] or assess(db,ROOT/"proofs")!=(report,splits):
            raise PermissionError("changed during load")
        return dict(freeze=digest(meta),data=output)


def validated(folder: Path) -> dict:
    from .train5 import prepare
    from .corpus53 import ROOT
    from coach import knowledge as kb
    batch=folder.resolve()
    if batch.parent.parent==Path(".local-grading/road40/6.1").resolve():
        return validated_snapshot(folder)
    if not batch.is_relative_to(Path("runs5").resolve()) or batch.name!="local":
        raise ValueError("select a local-only export")
    def read(name: str) -> bytes:
        p=batch/name
        if p.is_symlink() or p.stat().st_size>32*2**20:
            raise ValueError("invalid file")
        return p.read_bytes()
    meta=json.loads(read("manifest.json"))
    if meta["scope"]!="local-only" or meta["transfer"] is not False or meta["release"] is not False:
        raise ValueError("wrong scope")
    source=ROOT/meta["review_run"]/"review"
    report,batches=prepare(source)
    if (report["status"]!="READY_LOCAL" or report["freeze"]!=meta["freeze"]
        or report["source_digest"]!=meta["source_digest"] or report["split"]!=meta["split"]):
        raise PermissionError("changed review, split or permissions")
    output={}
    for split in ("train","dev"):
        rows=[json.loads(line) for line in read(split+".jsonl").splitlines()]
        if not rows or rows!=batches[split] or kb.digest(rows)!=meta["checksums"][split]:
            raise ValueError("modified output")
        output[split]=rows
    return dict(freeze=report["freeze"],data=output)


if __name__=="__main__":
    import sys
    if sys.stdout.isatty():
        raise SystemExit("Use tools.train5")
    print(json.dumps(validated(Path(sys.argv[1]))))
