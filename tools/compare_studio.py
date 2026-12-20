"""Offline FL Studio retrieval probe. Never download models or use learner submissions."""
import argparse
import csv
import os
from pathlib import Path
import sys
from time import perf_counter,process_time
import statistics
from unittest.mock import patch

from coach import hybrid,knowledge as kb
from coach.review import exclusive

FROZEN="da97732b3c77c961a13ada238e84817ff69392e4b8de4ead9e73893feadb1e17"


def peak_memory_mib() -> float | None:
    """Report the process high-water mark, not just the model's allocation."""
    if sys.platform=="win32":
        import ctypes as ct
        from ctypes import wintypes as wt

        class Counters(ct.Structure):
            _fields_=[("size",wt.DWORD),("faults",wt.DWORD),("peak",ct.c_size_t),
                      ("remaining",ct.c_size_t*7)]

        current=ct.WinDLL("kernel32").GetCurrentProcess
        current.restype=wt.HANDLE
        memory=ct.WinDLL("psapi").GetProcessMemoryInfo
        memory.argtypes=[wt.HANDLE,ct.POINTER(Counters),wt.DWORD]
        memory.restype=wt.BOOL
        counters=Counters()
        counters.size=ct.sizeof(counters)
        if not memory(current(),ct.byref(counters),counters.size):
            return None
        return round(counters.peak/1024**2,2)
    if sys.platform in {"linux","darwin"}:
        import resource
        peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return round(peak/(1024**2 if sys.platform=="darwin" else 1024),2)
    return None


def evaluate_serving_path(records: list[dict], index: str, folder: Path) -> dict:
    """Measure the opt-in production route with a warm cache and its lexical guard."""
    latencies=[]
    with patch.dict(os.environ,DAW_MINILM=str(folder),DAW_RETRIEVAL="rerank"):
        start=process_time()
        for row in records:
            t=perf_counter()
            version,results=hybrid.search(row["query"],kb.DEFAULT)
            latencies.append(1000*(perf_counter()-t))
            if version!=index:
                raise ValueError("generation changed")
            row["predictions"]["serving"]=[r["id"] for r in results]
            row["serving_ms"]=round(latencies[-1],2)
        cpu=process_time()-start
    return dict(cpu_seconds=round(cpu,3),median_ms=round(statistics.median(latencies),2),
                p95_ms=round(sorted(latencies)[(95*len(latencies)-1)//100],2))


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
    before=peak_memory_mib()
    start=perf_counter()
    cpu=process_time()
    model=hybrid.minilm(args.model)
    load_ms=round(1000*(perf_counter()-start),2)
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
    comparison_cpu=process_time()-cpu
    comparison_seconds=perf_counter()-start
    serving=evaluate_serving_path(records,index,args.model)
    scores={}
    for mode in (*hybrid.MODES,"serving"):
        ranks=[next((i for i,k in enumerate(r["predictions"][mode],1) if k==r["id"]),99) for r in records]
        scores[mode]=dict(top1=ranks.count(1),top3=sum(n<=3 for n in ranks),
                          mrr5=round(statistics.mean(1/n if n<=5 else 0 for n in ranks),4))
    summary=dict(split=args.split,questions=len(records),index=index,model=model.name,revision=model.revision,
                 cpu=round(comparison_cpu,2),seconds=round(comparison_seconds,2),load_ms=load_ms,
                 before_peak_mib=before,peak_mib=peak_memory_mib(),warm_serving=serving,
                 first_ms=records[0]["ms"],median_ms=statistics.median(r["ms"] for r in records),scores=scores)
    print(summary)
    exclusive(args.output,dict(summary,records=records))


if __name__=="__main__":
    main()
