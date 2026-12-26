"""Fail closed on stale or incomplete local train/dev snapshots. Never publish a test partition."""
from collections import Counter
from datetime import date
from pathlib import Path
from .store59 import manifest,records


def validate_rows(folder:Path,report:dict,assignments:dict[str,str],today:date)->None:
    counts=Counter(assignments.values())
    if (report.get("schema")!="7.8" or set(counts)!={"train","dev","test"}
            or dict(counts)!=report["split"] or any(type(v)!=int for v in report["split"].values())
            or not report["permission_expiry"] or date.fromisoformat(report["permission_expiry"])<=today
            or set(report["parts"])!={"train","dev"} or (folder/"test").exists()):
        raise ValueError("invalid split or expired permission")
    seen=set()
    for name in ("train","dev"):
        path=folder/name
        meta=manifest(path)
        if meta["digest"]!=report["parts"][name] or meta["total"]!=counts[name]:
            raise ValueError("snapshot count or version mismatch")
        for r in records(path,name):
            if assignments.get(r["id"])!=name or r["id"] in seen:
                raise ValueError("split overlap or unassigned record")
            seen.add(r["id"])
        if manifest(path)!=meta:
            raise ValueError("manifest changed during validation")
    if len(seen)!=counts["train"]+counts["dev"]:
        raise ValueError("missing rows")
