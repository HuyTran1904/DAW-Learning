"""Compare exported audits by stable ID. Never installed into the runtime index."""
from __future__ import annotations
import csv
import json
from pathlib import Path

from coach import course13 as course

DOC=Path("docs/v14")
FILES=("coverage-by-lesson.csv","coverage-dense.csv")


def read(path: Path) -> dict[str,dict]:
    with path.open(encoding="utf8") as handle:
        rows={r["id"]:r for r in csv.DictReader(handle)}
    if len(rows)!=350:
        raise ValueError("incomplete audit")
    return rows


def compare() -> None:
    a,b,c,d=[read(root/name) for root in (Path("docs/v13"),DOC) for name in FILES]
    if not a.keys()==b.keys()==c.keys()==d.keys():
        raise ValueError("different lessons")
    changes=[]
    for key,base in a.items():
        versions=[r[key] for r in (a,b,c,d)]
        if len({r["query"] for r in versions})!=1 or not all(r["practice"]=="True" for r in versions):
            raise ValueError("mismatched task")
        lesson=json.loads((course.graph.DATA/(key+".json")).read_bytes())
        rank=[int(r["rank"]) for r in versions]
        top=base["top3"].split()
        prior=("common miss" if not any(rank[:2]) else "dense gain" if not rank[0]
               else "dense loss" if not rank[1] else "hit")
        changes.append(dict(id=key,topic=base["goal"],baseline=prior,
            first=a[top[0]]["goal"],second=a[top[1]]["goal"],third=a[top[2]]["goal"],
            intent=lesson["problem"],check=lesson["steps"][0]["check"],
            fts13=rank[0],dense13=rank[1],fts14=rank[2],dense14=rank[3],
            fts_outranked=" ".join(c[key]["top3"].split()[:(rank[2] or 4)-1]),
            dense_outranked=" ".join(d[key]["top3"].split()[:(rank[3] or 4)-1])))
    with (DOC/"lesson-delta.csv").open("w",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,changes[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(changes)
    for group in ("common miss","dense gain","dense loss"):
        selected=[x for x in changes if x["baseline"]==group]
        print(group,len(selected),[r["id"] for r in selected if not r["dense14"]])


if __name__=="__main__":
    compare()
