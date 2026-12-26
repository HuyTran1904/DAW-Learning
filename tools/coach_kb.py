"""Local catalog administrator. Only collect connects to publishers."""
import argparse
import csv
import json
from collections import Counter
from contextlib import closing
from pathlib import Path
import sqlite3
import time

from coach import grading_library as baseline
from coach import knowledge as kb, review
from coach.collect import collect, seeds, quarantine, ROOT, save


def evaluate(split: str,root: Path=kb.DEFAULT) -> dict:
    if split=="legacy":
        with Path("tests/retrieval_queries.csv").open(encoding="utf-8-sig") as f:
            cases=[dict(question=r["question"],source=r["source_id"],section=r["section"],
                        scope="source" if r["source_id"] else "outside") for r in csv.DictReader(f)]
    else:
        cases=json.loads(Path(f"tests/coach_{split}.json").read_text("utf8"))
    output={}
    with closing(sqlite3.connect(":memory:")) as db:
        baseline.ensure_index(db)
        for mode in ("old","new"):
            ranks=[]
            misses=[]
            declines=outside=0
            times=[]
            for idx,c in enumerate(cases):
                if c["scope"]=="missing":
                    continue
                t=time.perf_counter()
                q=c["question"]
                rows=baseline.retrieve(db,q,limit=5) if mode=="old" else kb.search(q,root)[1]
                times.append((time.perf_counter()-t)*1000)
                if c["scope"]=="outside":
                    outside+=1
                    declines+=not rows
                    if rows:
                        misses.append([idx+1,rows[0]["id"]])
                else:
                    rank=next((i+1 for i,r in enumerate(rows) if (r["id"],r["section"])==(c["source"],c["section"])),0)
                    ranks.append(rank)
                    if rank!=1:
                        misses.append([idx+1,c["source"],rank,[r["id"] for r in rows[:3]]])
            warm=sorted(times[1:])
            output[mode]=dict(n=len(ranks),top1=ranks.count(1),top3=sum(0<i<=3 for i in ranks),
                              mrr=round(sum(1/i for i in ranks if i)/len(ranks),4),empty=declines,outside=outside,
                              first_ms=times[0],p50_ms=warm[len(warm)//2],p95_ms=warm[int(.95*len(warm))],errors=misses)
    return output


def main() -> None:
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices="audit collect validate build query evaluate status remove rollback import".split())
    parser.add_argument("value",nargs="?")
    parser.add_argument("--root",type=Path,default=kb.DEFAULT)
    parser.add_argument("--resume",action="store_true")
    parser.add_argument("--dry-run",action="store_true")
    parser.add_argument("--split",choices=["legacy","validation","test","holdout","blind"],default="validation")
    parser.add_argument("--output",type=Path,help="Fresh directory for this run, reuse only with collect --resume")
    args=parser.parse_args()
    out=args.output or ROOT
    root=args.root
    cmd=args.command
    result: object
    if cmd=="collect":
        if not args.dry_run and not args.resume and (out/"collection.json").exists():
            parser.error("existing checkpoint, use --resume or a new --output")
        result=seeds() if args.dry_run else Counter(v["status"] for v in collect(out,resume=args.resume).values())
    elif cmd=="import":
        pending=quarantine(Path(args.value))
        review.exclusive(out/"pending.json",pending)
        result=len(pending)
    elif cmd in ("audit","validate"):
        rows=[r for r in kb.catalog() if r["id"] not in kb.revoked(root)]
        result=review.audit(rows) if cmd=="audit" else review.validate(rows)
    elif cmd=="build":
        result=kb.build(root)
    elif cmd=="evaluate":
        result=evaluate(args.split,root)
    elif cmd=="query":
        version,items=kb.search(args.value,root)
        result=dict(version=version,items=[{k:r[k] for k in ("id","section","url","score","reason")} for r in items])
    elif cmd=="remove":
        result=kb.remove(args.value,root)
    elif cmd=="rollback":
        result=kb.rollback(root)
    else:
        version=kb.active(root)
        if version:
            kb.verify(root,version)
        result=dict(active=version,revoked=kb.revoked(root))
    if args.output and cmd not in {"collect","import","query","remove","rollback","build"}:
        review.exclusive(out/(cmd+("-"+args.split if cmd=="evaluate" else "")+".json"),result)
    print(json.dumps(result,ensure_ascii=True))


if __name__=="__main__":
    main()
