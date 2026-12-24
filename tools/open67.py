"""Open author-labelled development panel only. Never use as a training batch."""
from pathlib import Path
from time import perf_counter
from statistics import quantiles
from hashlib import sha256
import json
import os
from tools.load59 import rss as peak
from coach import knowledge as kb
from api.coaching import Question,coach

def cases()->list[tuple[str,str]]:
    data=Path(__file__).with_suffix(".tsv").read_bytes().replace(b"\r\n",b"\n")
    if sha256(data).hexdigest()!="8f26171578945792f5cfdf5e08bd0a57be65d6d28414401bcae25e2bc1a4e4ee":
        raise ValueError("open bank changed")
    return [(sid,q) for line in data.decode().splitlines() for sid,*qs in [line.split("|")] for q in qs]


def evaluate(daw:str,panel:list[tuple[str,str]]|None=None)->dict:
    generation=kb.active()
    panel=cases() if panel is None else panel
    misses=[]
    failures=[]
    elapsed=[]
    ranks=[]
    primary=0
    invalid=0
    reranked=0
    false_refusals=0
    for i,(sid,q) in enumerate(panel):
        start=perf_counter()
        if os.getenv("DAW_RETRIEVAL")=="rerank":
            from coach import hybrid
            version,found=hybrid.search(q,kb.DEFAULT,daw=daw)
        else:
            version,found=kb.search(q,daw=daw)
        elapsed.append((perf_counter()-start)*1000)
        if generation!=version:
            raise ValueError("generation changed")
        answer=coach(Question(question=q,daw=daw))
        reranked+=int('MiniLM' in answer.retrieval)
        refs=[s.id.split(":")[0] for s in answer.sources]
        invalid+=sum(ref not in {r["id"] for r in kb.catalog()} or ref in kb.revoked(kb.DEFAULT) for ref in refs)
        if sid=="-":
            if refs or answer.clips or answer.scope=="knowledge":
                failures.append((i,answer.scope,refs))
            continue
        false_refusals+=int(not refs)
        primary+=int(bool(refs) and refs[0]==sid)
        rank=next((n for n,row in enumerate(found[:5],1) if row["id"]==sid),0)
        ranks.append(rank)
        if rank!=1:
            misses.append((i,sid,rank,[r["id"] for r in found[:3]]))
    n=len(ranks)
    hits=sum(0<r<=3 for r in ranks)
    mrr=sum(1/r for r in ranks if r)/n
    return dict(generation=generation,daw=daw,n=n,hit1=ranks.count(1),hit3=hits,mrr5=round(mrr,5),
                primary=primary,invalid=invalid,reranked=reranked,false_refusals=false_refusals,refusals=len(panel)-n,errors=failures,misses=misses,
                p95_ms=round(quantiles(elapsed,n=20)[18],2),peak=peak(),
                passed=ranks.count(1)>=.85*n and hits>=.92*n and mrr>=.90 and not failures and not invalid)


if __name__=="__main__":
    kb.build()
    reports=[evaluate(d) for d in ("","FL Studio")]
    with (Path(os.environ["DAW_RUN"])/"open67.json").open("x",encoding="utf8") as f:
        json.dump(reports,f)
    for report in reports:
        print({k:v for k,v in report.items() if k not in ("misses","errors")},len(report["errors"]))
    if not all(r["passed"] for r in reports):
        raise SystemExit(2)
