"""Offline paired blind review. Never populate reviewer scores."""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
from statistics import mean

from .panel13 import CASES, EXTRA, HEADER, SLOTS, GROUPS, fingerprint, read, evaluate, kb

FORMAT="paired-pc14-v1"


def dump(file: Path, obj: object) -> None:
    with file.open("x",encoding="utf8") as f:
        json.dump(obj,f,ensure_ascii=False,indent=2)


def collect(path: Path) -> None:
    kb.build(kb.DEFAULT)
    cases=list(CASES)+EXTRA
    dump(path,[[c.kind,c.prompt,evaluate(c,"scoped",kb.DEFAULT)[0]] for c in cases])


def export(folder: Path, old: list, new: list) -> None:
    if len(old)!=36 or len(new)!=36 or len({p for _,p,_ in old})!=36:
        raise ValueError("count")
    folder.mkdir()
    rng=secrets.SystemRandom()
    pairs=list(zip(old,new,strict=True))
    rng.shuffle(pairs)
    order=[0,1]*18
    rng.shuffle(order)
    rows=[]
    key={}
    for i,(a,b) in enumerate(pairs):
        if a[:2]!=b[:2] or a[0] not in GROUPS:
            raise ValueError("case mismatch")
        for j in range(2):
            method=j^order[i]
            kind,question,answer=(a,b)[method]
            if not answer.strip() or any(x in answer.lower() for x in ("v13","v14","pc-14","pc-13")):
                raise ValueError("empty or unblinded")
            code=f"{i+1:02}{'AB'[j]}"
            row=[code,GROUPS[kind],question,answer]+[""]*7
            rows.append(row)
            key[code]=dict(method=method,digest=fingerprint(row),group=kind)
    for slot in SLOTS:
        with (folder/(slot+".csv")).open("x",encoding="utf-8-sig",newline="") as f:
            writer=csv.writer(f)
            writer.writerow(HEADER)
            writer.writerows(rows)
    dump(folder.parent/(folder.name+".private.json"),dict(version=FORMAT,rows=key))
    dump(folder/"status.json",dict(version=FORMAT,status="NOT RUN",scenarios=36,ratings=0))


def grade(folder: Path) -> dict:
    if any(p.name not in {"status.json","review-1.csv","review-2.csv"} for p in folder.iterdir()):
        raise ValueError("unexpected file or private key")
    key=json.loads((folder.parent/(folder.name+".private.json")).read_bytes())
    if key["version"]!=FORMAT or json.loads((folder/"status.json").read_bytes())["version"]!=FORMAT:
        raise ValueError("version")
    lookup=key["rows"]
    if set(lookup)!={f"{i+1:02}{letter}" for i in range(36) for letter in "AB"}:
        raise ValueError("ids")
    a,b=[read(folder/(slot+".csv"),lookup,set(lookup)) for slot in SLOTS]
    disputes=[]
    critical=[]
    results={}
    for k in lookup:
        if max(a[k][1],b[k][1]):
            critical.append(k)
        if (a[k][1]!=b[k][1] or abs(sum(a[k][0])-sum(b[k][0]))>=3 or
            any(abs(x-y)==2 for x,y in zip(a[k][0],b[k][0],strict=True))):
            disputes.append(k)
    for m in range(2):
        scores={k:(sum(a[k][0])+sum(b[k][0]))/2 for k in lookup if lookup[k]["method"]==m}
        results[str(13+m)]={"mean":mean(scores.values()),
            "groups":{g:mean(score for k,score in scores.items() if lookup[k]["group"]==g) for g in GROUPS}}
    status="BLOCKED" if critical or disputes else "PASS" if results["14"]["mean"]>=8 else "FAIL"
    return dict(status=status,critical=critical,disputes=disputes,ratings=144,results=results)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["collect","export","grade"])
    p.add_argument("path",type=Path)
    args=p.parse_args()
    if os.getenv("GEMINI_API_KEY") or not os.getenv("DAW_RUN"):
        raise SystemExit("offline only")
    if args.action=="collect":
        collect(args.path)
    elif args.action=="export":
        export(args.path,*[json.loads((args.path.parent/(str(n)+".json")).read_bytes()) for n in (13,14)])
    else:
        print(json.dumps(grade(args.path)))
