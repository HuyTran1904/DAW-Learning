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


def validated(folder: Path) -> dict:
    from .train5 import prepare
    from .corpus53 import ROOT
    from coach import knowledge as kb
    batch=folder.resolve()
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
