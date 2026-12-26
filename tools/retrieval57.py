"""CPU-only open evaluation. Does not select a model or read held questions for grading."""
from __future__ import annotations

from collections import Counter
import csv
import json
from math import ceil
import os
from pathlib import Path
from time import perf_counter

from api.coaching import Question,coach
from coach import hybrid,knowledge as kb
from coach.review import can_embed
from .knowledge35 import cases


def panel() -> list[dict]:
    rows=list(csv.DictReader(Path(__file__).with_name("open_fl57.tsv").read_text("utf8").splitlines(),delimiter="\t"))
    counts=Counter(r["id"] for r in kb.catalog())
    if len(rows)!=24 or len({r["question"] for r in rows})!=24 or any(counts[r["id"]]!=1 for r in rows):
        raise ValueError("incomplete FL panel")
    return rows


def metrics(ranks: list[int]) -> dict:
    if not ranks:
        return dict(n=0,mrr5=None)
    return dict(n=len(ranks),hit1=ranks.count(1),hit3=sum(1<=n<=3 for n in ranks),
                mrr5=round(sum(1/n for n in ranks if 1<=n<=5)/len(ranks),4))


def evaluate() -> None:
    out=Path(os.environ["DAW_RUN"])
    index=kb.active(kb.DEFAULT)
    allowed={r["id"] for r in kb.catalog() if can_embed(r) and r["id"] not in kb.revoked(kb.DEFAULT)}
    encoder=hybrid.minilm(Path(os.environ["DAW_MINILM"]))
    dev=[(r["question"],r["expected"]) for r in cases() if r["split"]=="dev"]
    summaries=[]
    for name,queries,daw in [("dev",dev,""),("devFL",dev,"FL Studio"),
                              ("panel",[(r["question"],r["id"]) for r in panel()],"FL Studio")]:
        checks=[]
        for text,target in queries:
            start=perf_counter()
            version,variants=hybrid.compare(text,kb.DEFAULT,encoder,daw=daw)
            if not index or version!=index:
                raise ValueError("changed index")
            variants["guarded"]=hybrid.guarded_ranking(variants)
            ranks={k:next((i for i,r in enumerate(hits[:5],1) if r["id"]==target),0)
                   for k,hits in variants.items()}
            elapsed=perf_counter()-start
            a=coach(Question(question=text,daw=daw,local=False,rerank=False))
            primary=a.sources[0].id.partition(":")[0] if a.sources else ""
            checks.append(dict(ranks=ranks,embeddable=target in allowed,primary=primary==target,
                         no_source=not primary,asks=a.scope=="missing",seconds=elapsed,
                         unexpected_observation=bool(a.observations)))
        times=sorted(r["seconds"] for r in checks)
        report=dict(group=name,index=index,encoder_revision=hybrid.REV,eligible_sources=len(allowed),
                all={k:metrics([r["ranks"][k] for r in checks]) for k in checks[0]["ranks"]},
                comparable={k:metrics([r["ranks"][k] for r in checks if r["embeddable"]]) for k in checks[0]["ranks"]},
                serving_fts={k:sum(r[k] for r in checks) for k in ("primary","no_source","asks","unexpected_observation")},
                comparison_p95=round(times[ceil(len(times)*.95)-1],4),teacher_review="NOT_RUN",entailment="NOT_RUN")
        print(json.dumps(report),flush=True)
        summaries.append(report)
        with (out/(name+"-ranks.json")).open("x",encoding="utf8") as f:
            json.dump(checks,f)
    with (out/"summary.json").open("x",encoding="utf8") as f:
        json.dump(summaries,f,indent=2)


if __name__=="__main__":
    evaluate()
