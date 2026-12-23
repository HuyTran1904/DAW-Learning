"""PC comparison on public development prompts. No learner files or sealed splits."""
import ctypes
import json
from math import ceil
import os
from pathlib import Path
import platform
import sys
from time import perf_counter, process_time

from api.coaching import MODEL, Question, coach, source
from coach import hybrid, knowledge as kb
from coach.runtime40 import memory
from .teacher_dialogues35 import assess
from .conversations35 import cases


def peak_mib() -> float:
    if sys.platform=="win32":
        from ctypes import wintypes as w
        class Counters(ctypes.Structure):
            _fields_=[("cb",w.DWORD),("faults",w.DWORD),
                       ("peak",ctypes.c_size_t),("others",ctypes.c_size_t*7)]
        data=Counters()
        data.cb=ctypes.sizeof(data)
        if not ctypes.windll.psapi.GetProcessMemoryInfo(w.HANDLE(-1),ctypes.byref(data),data.cb):
            raise OSError("memory counters")
        return round(data.peak/2**20,1)
    import resource
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1)


def probe(mode: str) -> int:
    if mode not in ("A","B","C"):
        raise ValueError("unsupported mode")
    connections=[]
    def guard(event: str, args: tuple) -> None:
        if event=="socket.connect":
            if mode=="A" or args[1]!=("127.0.0.1",11434):
                raise PermissionError("unexpected destination")
            connections.append(True)
    sys.addaudithook(guard)
    rows=cases()
    sample=[rows[i] for i in (20,21,22,23,24,25,26,27,28,0,1,3,4,7,10,11)]
    # Additional open integration cases exercise genuine multi-candidate rankings.
    # Accept either FL chapter where both cover the operation.
    multi=[("EQ là gì",("fl-peq2","fl-eq")),("cách kiểm tra mono",("fl-shaper","fl-fold")),
           ("piano roll",("fl-piano",)),("chỉnh EQ",("fl-peq2","fl-eq"))]
    sample.extend(dict(first=question,expected=targets[0],targets=targets) for question,targets in multi)
    version=kb.active(kb.DEFAULT)
    known={source(r).id:source(r) for r in kb.catalog() if r["id"] not in kb.revoked(kb.DEFAULT)}
    results=[]
    for row in sample:
        q=Question(question=row["first"],device="cpu",local=mode!="A",rerank=mode=="C",daw="FL Studio")
        start=perf_counter()
        cpu=process_time()
        answer=coach(q)
        elapsed=round(perf_counter()-start,3)
        expected=row.get("targets",[row["expected"]])
        score=assess(answer,row["expected"],known,version)
        correct=any(assess(answer,chapter,known,version)["ok"] for chapter in expected)
        results.append(dict(seconds=elapsed,python_cpu=round(process_time()-cpu,3),
                            ok=correct,linked=score["linked"],model=answer.model_id,
                            retrieval=answer.retrieval,fallback=answer.fallback))
    times=sorted(r["seconds"] for r in results[1:])
    verified=sum(bool(r["model"]) for r in results)
    ranked=sum("MiniLM" in r["retrieval"] for r in results)
    summary=dict(profile=mode,version=version,os=platform.platform(),cpu=platform.processor(),
                 logical_cpus=os.cpu_count(),total_mib=memory()[0],peak_python_mib=peak_mib(),
                 model=MODEL if verified else "",minilm=hybrid.REV if ranked else "",
                 calls=len(results),verified=verified,reranked=ranked,
                 fallback=sum(bool(r["fallback"]) for r in results),
                 matched=sum(r["ok"] for r in results),linked=sum(r["linked"] for r in results),
                 first_seconds=results[0]["seconds"],warm_p50=times[ceil(len(times)*.5)-1],
                 warm_p95=times[ceil(len(times)*.95)-1],loopback_connections=len(connections),
                 teaching="NOT_RUN",completion_time="NOT_RUN")
    print(json.dumps(summary),flush=True)
    target=Path(os.environ["DAW_RUN"])/(mode+".json")
    with target.open("x",encoding="utf8") as f:
        json.dump(dict(summary=summary,turns=results),f,ensure_ascii=False,indent=2)
    return int(not (kb.active(kb.DEFAULT)==version and (mode=="A" or verified)
                    and (mode!="C" or ranked)))


if __name__=="__main__":
    raise SystemExit(probe(sys.argv[1]))
