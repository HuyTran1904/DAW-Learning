"""Frozen topic-disjoint probe. A citation match does not certify the answer."""
from pathlib import Path
from collections import Counter
import argparse
import csv
import hashlib
from time import perf_counter
from api.coaching import Question, coach
from coach import knowledge as kb
from coach.intent import fold
from coach.review import exclusive

FROZEN="8d83f7af507f1c7efece7284901dbc9cbb7e2786bafb8acc5aea4137d27b0096"


def cases() -> list[dict]:
    raw=Path(__file__).with_suffix(".tsv").read_bytes().replace(b"\r\n",b"\n")
    if hashlib.sha256(raw).hexdigest()!=FROZEN:
        raise ValueError("frozen questions changed")
    topics=list(csv.DictReader(raw.decode("utf8").splitlines(),delimiter="\t"))
    counts=Counter(r["id"] for r in kb.catalog())
    if len({r["id"] for r in topics})!=100 or any(counts[r["id"]]!=1 for r in topics):
        raise ValueError("ambiguous or absent keys")
    pack=[dict(split=r["split"],expected=r["id"],question=r[field]) for r in topics
          for field in ("first","second","third")]
    if len({fold(r["question"]) for r in pack})!=300:
        raise ValueError("duplicate question")
    return pack


def evaluate(split: str, output: Path, *, daw: str = "") -> None:
    version=kb.build()
    rows=[]
    start=perf_counter()
    for i,row in enumerate(cases()):
        if row["split"]!=split:
            continue
        q=row["question"]
        gen,found=kb.search(q,daw=daw)
        if gen!=version:
            raise RuntimeError("index changed")
        answer=coach(Question(question=q,daw=daw))
        rank=next((n for n,r in enumerate(found[:5],1) if r["id"]==row["expected"]),0)
        refs=[s.id for s in answer.sources]
        rows.append(dict(case=i,rank=rank,primary=bool(refs and refs[0].split(":")[0]==row["expected"]),
                         refs=refs,action=answer.next_action,summary=answer.summary))
    metrics=dict(split=split,count=len(rows),hit1=sum(r["rank"]==1 for r in rows),
                 hit3=sum(0<r["rank"]<=3 for r in rows),
                 mrr5=round(sum(1/r["rank"] for r in rows if r["rank"])/len(rows),4),
                 primary=sum(r["primary"] for r in rows),seconds=round(perf_counter()-start,2))
    if daw:
        metrics["daw"]=daw
    print(metrics)
    exclusive(output,dict(version=version,metrics=metrics,answers=rows))


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--split",choices=["dev","held"],required=True)
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--daw",choices=["FL Studio"],default="")
    args=cli.parse_args()
    evaluate(args.split,args.output,daw=args.daw)
