"""Offline ranking + contract simulation. Never loads a provider or sends a request."""
import argparse
import hashlib
import json
import os
import random
import statistics
import time
from pathlib import Path
from math import ceil
from coach import graph12 as graph, hybrid, knowledge as kb
from coach.gemini11 import Context, payload
from coach.teaching11 import LessonChoice, CONTRACT, compose, intents

HERE=Path(__file__).resolve().parent


def dataset(name: str) -> list[tuple[str,list[set[str]],str]]:
    data=(HERE/(name+".tsv")).read_bytes().replace(b"\r\n",b"\n")
    if name!="graph11":
        expected=json.loads((HERE.parent/"docs"/"v12"/(name+".json")).read_bytes())
        if hashlib.sha256(data).hexdigest()!=expected["sha256"]:
            raise ValueError("dataset changed")
    cases=[]
    for number,line in enumerate(data.decode().splitlines(),1):
        if name=="graph11" and not line.startswith("hold|"):
            continue
        family,labels,text=line.rsplit("|",2)
        cases.append((f"{number}.{family}",[] if labels=="-" else [set(i.split(",")) for i in labels.split("+")],text))
    return cases


def trial(mode: str, question: str, root: Path) -> dict:
    start=time.perf_counter()
    trace=[]
    paths={}
    if mode in ("fts","hybrid"):
        version,found=(kb.search if mode=="fts" else hybrid.search)(question,root,daw="FL Studio")
        candidates=ranked=list(dict.fromkeys(r["id"] for r in found))
        rows=kb.lookup(tuple(ranked[:4]),root)[1] if ranked else []
    else:
        if mode=="agent":
            from coach.agent12 import resolve
            state=resolve(question,root,graph=True)
            trace=[s.model_dump() for s in state.trace]
            result=state.result
        else:
            result=graph.search(question,root)
        version,rows=result.generation,result.rows
        candidates,ranked,paths=result.candidates,result.ranked,result.paths
    accepted=[]
    used=[]
    size=0
    error=""
    if rows:
        try:
            if version!=kb.active(root):
                raise ValueError("generation")
            notes=[r for r in rows[:4] if len(r["note"])<=400]
            context=Context(question=question,topics=intents(question),
                            facts=[f"S{i}|"+r["note"] for i,r in enumerate(notes)])
            body=payload(context,CONTRACT,LessonChoice,"offline-fixture-only")
            content=body["contents"][0]["parts"][0]["text"]
            size=len(content.encode())
            ids=[x.partition("|")[0] for x in json.loads(content)["facts"]]
            accepted=[notes[int(i[1:])]["id"] for i in ids]
            mock=LessonChoice(evidence_ids=ids,method="compare",check="Bạn nghe thấy gì khi so hai bản?")
            answer=compose(context,mock,summary=notes[0]["note"],action="Thử lại cùng mốc.",
                           limitation="Chưa đo.",required=set(ids))
            used=[notes[int(c.evidence_ids[0][1:])]["id"] for c in answer.claims]
        except ValueError:
            error="rejected"
    return dict(candidates=candidates,ranked=ranked,payload=accepted,used=used,bytes=size,error=error,
                paths=paths,trace=trace,ms=round(1000*(time.perf_counter()-start),2))


def measure(mode: str, name: str, root: Path, seed: int) -> tuple[dict,list[dict]]:
    cases=dataset(name)
    random.Random(seed).shuffle(cases)
    details=[]
    for ident,labels,question in cases:
        data=trial(mode,question,root)
        positions=[next((i for i,s in enumerate(data["ranked"],1) if s in group),0) for group in labels]
        coverage={key:all(group.intersection(data[key]) for group in labels) for key in ("candidates","ranked","payload","used")}
        details.append(dict(case=ident,positions=positions,complete=coverage,**data))
    times=sorted(row["ms"] for row in details)
    positions=[p for row in details for p in row["positions"]]
    report=dict(mode=mode,set=name,cold_ms=details[0]["ms"],p50=statistics.median(times),
                p95=times[ceil(.95*len(times))-1],max_bytes=max(x["bytes"] for x in details),
                recall3=[sum(0<p<=3 for p in positions),len(positions)],
                mrr5=round(statistics.mean(1/p if 0<p<=5 else 0 for p in positions),4))
    for category in ("single","multi","reject"):
        rows=[x for x in details if category==("reject" if not x["positions"] else "single" if len(x["positions"])==1 else "multi")]
        if not rows:
            continue
        if category=="reject":
            report[category]=dict(n=len(rows),wrong=sum(bool(x["payload"]) for x in rows))
        else:
            pos=[p for row in rows for p in row["positions"]]
            report[category]=dict(n=len(rows),top1=sum(1 in x["positions"] for x in rows),
                recall3=[sum(0<p<=3 for p in pos),len(pos)],
                **{k:sum(x["complete"][k] for x in rows) for k in rows[0]["complete"]})
    return report,details


def main() -> None:
    parser=argparse.ArgumentParser()
    parser.add_argument("--sets",nargs="+",choices=["dev12","hold12","sealed12","confirm12","graph11"],default=["dev12"])
    parser.add_argument("--modes",nargs="+",choices=["fts","hybrid","graph","agent"],default=["fts","hybrid","graph"])
    parser.add_argument("--seed",type=int,default=1201)
    args=parser.parse_args()
    out=Path(os.environ["DAW_RUN"])
    root=kb.DEFAULT
    version=kb.prepare(root)
    key=graph.install(root)
    summary=[]
    for name in args.sets:
        for mode in args.modes:
            report,rows=measure(mode,name,root,args.seed)
            summary.append(report)
            (out/f"{name}-{mode}.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),"utf8")
            print(report,flush=True)
    peak=None
    if os.name=="nt":
        import ctypes
        values=(ctypes.c_size_t*10)()
        values[0]=ctypes.sizeof(values)
        if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(values),ctypes.sizeof(values)):
            peak=round(values[1]/1048576,1)
    result=dict(seed=args.seed,simulation=True,index=version,graph=key,
                retrieval=os.environ.get("DAW_RETRIEVAL"),peak_MiB=peak,summary=summary)
    (out/"summary.json").write_text(json.dumps(result,indent=2),"utf8")


if __name__=="__main__":
    main()
