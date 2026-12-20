"""Offline FL Studio retrieval probe. Never download models or use learner submissions."""
import argparse
import csv
from pathlib import Path
from time import perf_counter,process_time
import statistics

from coach import hybrid,knowledge as kb
from coach.review import exclusive

FROZEN="da97732b3c77c961a13ada238e84817ff69392e4b8de4ead9e73893feadb1e17"


def main() -> None:
    cli=argparse.ArgumentParser()
    cli.add_argument("--model",type=Path,required=True)
    cli.add_argument("--split",choices=["dev","held"],required=True)
    cli.add_argument("--output",type=Path,required=True)
    args=cli.parse_args()
    with Path(__file__).with_name("eval_studio35.tsv").open(encoding="utf8") as f:
        cases=list(csv.DictReader(f,delimiter="\t"))
    if kb.digest(cases)!=FROZEN:
        raise ValueError("probe changed")
    index=kb.build()
    start=perf_counter()
    cpu=process_time()
    model=hybrid.minilm(args.model)
    records=[]
    for case in cases:
        if case["split"]!=args.split:
            continue
        t=perf_counter()
        version,modes=hybrid.compare(case["query"],kb.DEFAULT,model)
        if version!=index:
            raise ValueError("generation changed")
        records.append(dict(case,ms=round(1000*(perf_counter()-t),2),
            predictions={k:[r["id"] for r in v] for k,v in modes.items()}))
    scores={}
    for mode in hybrid.MODES:
        ranks=[next((i for i,k in enumerate(r["predictions"][mode],1) if k==r["id"]),99) for r in records]
        scores[mode]=dict(top1=ranks.count(1),top3=sum(n<=3 for n in ranks),
                          mrr5=round(statistics.mean(1/n if n<=5 else 0 for n in ranks),4))
    summary=dict(split=args.split,questions=len(records),index=index,model=model.name,revision=model.revision,
                 cpu=round(process_time()-cpu,2),seconds=round(perf_counter()-start,2),
                 first_ms=records[0]["ms"],median_ms=statistics.median(r["ms"] for r in records),scores=scores)
    print(summary)
    exclusive(args.output,dict(summary,records=records))


if __name__=="__main__":
    main()
