"""Build a local, non-exportable editorial review queue. No learner inputs."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
from html import escape
import json
import os
from pathlib import Path
import re
from typing import Literal

from coach import knowledge as kb
from .prepare40 import Candidate, PRIVATE, Strict, canonical

ROOT=Path(".local-grading/road40/5.3").resolve()
VERSION="5.3.1"
CHECKED={"fl-playlist","fl-automation","fl-render"}


class Decision(Strict):
    item: str
    digest: str
    role: Literal["teacher","owner"]
    reviewer: str
    verdict: Literal["accept","reject","revoke"]
    reason: str
    day: date
    version: Literal["5.3.1"]


def save(path: Path, data: object) -> None:
    with path.open("x",encoding="utf8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)


def group(row: dict) -> str:
    skill=row["skill"].casefold()
    if skill in {"mix","mixing","master","mastering","lowend","bus"}:
        return "mix"
    if skill in {"fl studio","recording notes","piano roll","patterns menu","midi","saving and exporting","fpc","channel rack"}:
        return "fl"
    if skill in {"harmony","voicing","theory","jazz","form"}:
        return "harmony"
    if skill in {"rhythm","melody","arrangement","genre","style","vocal","vocal production","pocket","song"}:
        return "production"
    return "other"


def draft(row: dict,key: str) -> Candidate:
    """Use only the project's authored exercise, no third-party article text."""
    exercise=row["exercise"]
    return Candidate(source_set="original",lesson=key,author="Codex",project="editorial-practice",
        family=key,provenance="exercise-"+key,request=exercise["question"],goal=row["objective"],
        readings=[],approved_answer=exercise["condition"]+" "+exercise["check"]+" "+exercise["exception"],
        reviewer_feedback="pending",revision=row.get("practice_revision") or kb.digest(exercise),recheck=exercise["check"],
        references=[row["id"]],split="train",approved=False)


def inspect(rows: list[dict],denied: set[str]) -> list[dict]:
    counts=Counter(r["id"] for r in rows)
    out=[]
    seen=set()
    for row in rows:
        sid=row["id"]
        key=kb.chapter_key(sid,row["section"],unique=counts[sid]==1)
        if key in seen:
            raise ValueError("duplicate chapter")
        seen.add(key)
        ok=kb.permitted(row) and sid not in denied
        metadata={name:row.get(name) for name in ("id","url","section","author","checked","language",
            "objective","evidence","rights","practice_revision","level","genres","skill","checksum")}
        metadata.update(key=key,version=row.get("version") or "unknown",display="metadata-only",
            retrieval=ok,revoked=sid in denied,train=False,transfer=False,release=False,
            checked_again="2026-12-23" if sid in CHECKED else None)
        out.append(metadata)
    return out


def queue(rows: list[dict],metadata: list[dict]) -> list[dict]:
    results=[]
    unique=set()
    for row,info in zip(rows,metadata,strict=True):
        label=group(row)
        key=info["key"]
        result=dict(key=key,group=label,source=row["id"],state="outside_scope")
        results.append(result)
        if not info["retrieval"]:
            result.update(state="withdrawn")
            continue
        if label=="other" or kb.workstation(row["id"]) not in (None,"FL Studio"):
            continue
        if not row.get("exercise") or "Codex" not in str(row.get("review")):
            result.update(state="missing_origin")
            continue
        try:
            item=draft(row,key)
        except (ValueError,KeyError):
            result.update(state="schema")
            continue
        pair=canonical(item.request)
        if pair in unique:
            result.update(state="duplicate")
            continue
        unique.add(pair)
        body=" ".join((item.request,item.goal,item.approved_answer,item.recheck))
        if PRIVATE.search(body) or re.search(r"\bheld(?:out)?\b",body,re.I):
            result.update(state="privacy_check")
            continue
        data=item.model_dump()
        # The legacy schema requires a split. It must never leave this boundary
        # as a real assignment, since all rows share the author and project.
        del data["split"]
        data["proposed_answer"]=data.pop("approved_answer")
        data.update(genre=row["genres"],level=row["level"],limit=row["exercise"]["exception"],
                    origin="Codex original practice · pending",source_revision=info["checksum"])
        result.update(state="quarantine",digest=kb.digest(data),candidate=data)
    return results


def build(folder: Path,index: Path) -> dict:
    if not folder.resolve().is_relative_to(ROOT) or not index.resolve().is_relative_to(ROOT):
        raise ValueError("isolated 5.3 directory required")
    folder.mkdir(parents=True,exist_ok=False)
    rows=kb.catalog()
    version=kb.build(index)
    kb.verify(index,version)
    metadata=inspect(rows,set(kb.revoked(index)))
    results=queue(rows,metadata)
    pending=[x for x in results if x["state"]=="quarantine"]
    report=dict(version=VERSION,index=version,records=len(rows),ids=len({r["id"] for r in rows}),
        urls=len({r["url"] for r in rows}),exercises=sum(bool(r.get("exercise")) for r in rows),
        checked_again=sum(bool(r["checked_again"]) for r in metadata),
        outcomes=dict(Counter(x["state"] for x in results)),groups=dict(Counter(x["group"] for x in pending)),
        pending=len(pending),eligible=0,exported=0,used=0,split={"train":0,"dev":0,"test":0},
        blockers=["rights","independent_review","single_connected_component"],
        records_digest=kb.digest(metadata),queue_digest=kb.digest(results))
    save(folder/"records.json",metadata)
    save(folder/"queue.json",results)
    save(folder/"manifest.json",report)
    with (folder/"review.html").open("x",encoding="utf8") as page:
        page.write("""<!doctype html><html lang=vi><meta charset=utf-8>
        <meta http-equiv=Content-Security-Policy content="default-src 'none'; style-src 'unsafe-inline'">
        <title>Duyệt bài tập FL Studio</title><style>body{background:#111b2b;color:#dde8f5;
        font:17px/1.6 system-ui;max-width:860px;margin:auto}article{border-top:1px solid #567;
        padding:1em 0}h2{color:#80d0ec}small{overflow-wrap:anywhere}</style>
        <h1>Bài tập chờ duyệt</h1><p>Chưa được huấn luyện. Kiểm nguồn, thao tác, giới hạn và cách nghe lại.
        Ghi nhận quyết định độc lập bằng công cụ corpus53.</p>""")
        for x in pending:
            c=x["candidate"]
            page.write("<article><small>"+escape(x["key"]+" · "+x["digest"])+"</small><h2>"+
                escape(c["request"])+"</h2><p>"+escape(c["goal"])+"</p><p>"+
                escape(c["proposed_answer"])+"</p></article>")
        page.write("</html>")
    return report


def decide(folder: Path,record: Decision) -> None:
    if not folder.resolve().is_relative_to(ROOT):
        raise ValueError("isolated folder required")
    manifest=json.loads((folder/"manifest.json").read_text("utf8"))
    rows=json.loads((folder/"queue.json").read_text("utf8"))
    if kb.digest(rows)!=manifest["queue_digest"] or record.day>date.today() or PRIVATE.search(record.reviewer+" "+record.reason):
        raise ValueError("stale or unsafe decision")
    from .batch57 import incoming
    rows+=incoming(folder)
    if len({x["key"] for x in rows})!=len(rows):
        raise ValueError("duplicate lesson")
    choice=next((x for x in rows if x["key"]==record.item and x["state"]=="quarantine"),None)
    if not choice or record.digest!=kb.digest(choice["candidate"]):
        raise ValueError("wrong revision")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{2,48}",record.reviewer):
        raise ValueError("use a reviewer alias")
    log=folder/"decisions.jsonl"
    previous=log.read_text("utf8").splitlines() if log.exists() else []
    if any(json.loads(line)["item"]==record.item and json.loads(line)["verdict"]=="revoke" for line in previous):
        raise ValueError("revoked")
    if record.verdict=="revoke":
        save(folder/("revoked-"+record.digest+".json"),dict(source=choice["source"],
             block=["export","dataset","adapter","deployment"],rollback="base"))
        index=(folder.parent/"kb").resolve()
        if not index.is_relative_to(ROOT) or not (index/"state.json").is_file():
            raise ValueError("unknown index")
        if choice.get("internal",True):
            kb.remove(choice["source"],index)
    with log.open("a",encoding="utf8") as f:
        f.write(record.model_dump_json()+"\n")


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decision",type=Path)
    parser.add_argument("--folder",type=Path)
    args=parser.parse_args()
    if args.decision and args.folder:
        decide(args.folder,Decision.model_validate_json(args.decision.read_bytes()))
    elif args.decision or args.folder:
        parser.error("--folder and --decision required together")
    else:
        root=Path(os.environ["DAW_RUN"])
        print(json.dumps(build(root/"review",root/"kb")))


if __name__=="__main__":
    main()
