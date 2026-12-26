"""Score development and held cases separately; group labels never enter retrieval."""
from pathlib import Path
from statistics import quantiles
from time import perf_counter
import os
import json

from coach import knowledge as kb
from coach.graph11 import retrieve


def main() -> None:
    kb.build()
    cases=[s.split("|") for s in Path(__file__).with_suffix(".tsv").read_text(encoding="utf8").splitlines()]
    results=[]
    for split in ("dev","hold"):
        for mode in ("fts","intent","graph"):
            ranks=[]
            bad=0
            times=[]
            for part,_,sid,q in cases:
                if split!=part:
                    continue
                start=perf_counter()
                rows=kb.search(q,daw="FL Studio")[1] if mode=="fts" else retrieve(q,kb.DEFAULT,"FL Studio",mode=="graph")
                times.append((perf_counter()-start)*1000)
                if sid=="-":
                    bad+=bool(rows)
                else:
                    ranks.append(next((i for i,r in enumerate(rows[:5],1) if r["id"]==sid),0))
            results.append(dict(split=split,mode=mode,n=len(ranks),hit1=ranks.count(1),hit3=sum(0<r<=3 for r in ranks),
                                mrr5=round(sum(1/r for r in ranks if r)/len(ranks),4),wrong_accept=bad,
                                p95_ms=round(quantiles(times,n=20)[18],1)))
            print(results[-1])
    with (Path(os.environ["DAW_RUN"])/"graph11.json").open("x",encoding="utf8") as f:
        json.dump(results,f)


if __name__=="__main__":
    main()
