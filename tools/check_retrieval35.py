"""Recompute retrieval gates on a frozen report. Runs entirely offline."""
import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from coach import knowledge as kb
from coach.review import exclusive
from .knowledge35 import cases


def audit(report: dict) -> dict:
    split=report["metrics"]["split"]
    if split not in {"dev","held"}:
        raise ValueError("unknown split")
    with TemporaryDirectory() as tmp:
        if report["version"]!=kb.build(Path(tmp)):
            raise ValueError("re-run probe against current sources")
    expected={i:r for i,r in enumerate(cases()) if r["split"]==split}
    rows=report["answers"]
    if len(rows)!=len(expected) or {r["case"] for r in rows}!=set(expected):
        raise ValueError("missing or duplicated answers")
    approved={r["id"]+":"+r["section"]:r["id"] for r in kb.catalog()}
    stats=Counter()
    for r in rows:
        rank=r["rank"]
        refs=r["refs"]
        if type(rank) is not int or not 0<=rank<=5 or not isinstance(refs,list):
            raise ValueError("rank or references")
        primary=bool(refs and approved.get(refs[0])==expected[r["case"]]["expected"])
        if primary!=r["primary"] and all(s in approved for s in refs):
            raise ValueError("primary mismatch")
        stats["unknown_refs"]+=sum(s not in approved for s in refs)
        stats["known_refs"]+=sum(s in approved for s in refs)
        stats["primary"]+=primary
        stats["other_source"]+=bool(refs) and not primary
        stats["no_source"]+=not refs
        stats["hit1"]+=rank==1
        stats["hit3"]+=0<rank<=3
    n=len(rows)
    mrr=sum(1/r["rank"] for r in rows if r["rank"])/n
    thresholds=dict(hit1=stats["hit1"]/n>=.85,hit3=stats["hit3"]/n>=.92,
                    mrr5=mrr>=.9,known_identifiers=stats["unknown_refs"]==0)
    return dict(split=split,n=n,counts=dict(stats),mrr5=round(mrr,4),checks=thresholds,
                retrieval="PASS" if all(thresholds.values()) else "FAIL",
                teaching_review="NOT_RUN",source_entailment="NOT_RUN")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("report",type=Path)
    cli.add_argument("--output",type=Path,required=True)
    args=cli.parse_args()
    result=audit(json.loads(args.report.read_text("utf8")))
    exclusive(args.output,result)
    print(result)
    raise SystemExit(0 if result["retrieval"]=="PASS" else 1)
