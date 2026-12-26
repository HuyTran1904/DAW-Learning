"""Reproducible public PC benchmark. Run under tools.road40, never import user history."""
from __future__ import annotations

import json
from math import ceil
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread, Event
from time import perf_counter
from unittest.mock import patch

from api.coaching import coach, Question
from coach import hybrid, knowledge as kb
from coach.runtime40 import MODELS, SEED, memory
from coach.tutor import LocalOllama
from .conversations35 import cases

EXTRA=[
    ("Viết vòng hợp âm R&B 4 ô nhịp giọng Dm ở 85 BPM","compose","D:4:85"),
    ("Gợi ý vòng hợp âm Neo Soul 8 bars Dm","compose","D:8:120"),
    ("Viết vòng hợp âm Pop 8 ô ở Đô trưởng","compose","C:8:120"),
    ("Em muốn làm bài Trap từ đầu đến cuối","project","Trap"),
    ("Em muốn làm bài Pop Ballad từ đầu đến cuối","project","Pop Ballad"),
    ("Em muốn làm bài Modern Pop từ đầu đến cuối","project","Modern Pop"),
    ("Em muốn làm bài Neo-Soul từ đầu đến cuối","project","Neo-Soul"),
    ("Em muốn làm bài Pop R&B từ đầu đến cuối","project","Pop R&B"),
    ("Em lỡ chọn tất cả, bỏ chọn thế nào trong FL?","clarify","missing"),
    ("Cắt phần thừa trong FL","clarify","missing"),
    ("Đo LUFS tệp này","limit","-"),
    ("Kiểm tra mono tại giây 1 và giây 4","limit","-"),
]
SCHEMA={"type":"object","properties":{"action":{"type":"string","enum":
        ["compose","project","clarify","limit","teach"]}},"required":["action"],"additionalProperties":False}


def gpu() -> int|None:
    try:
        return int(subprocess.check_output(["nvidia-smi","--query-gpu=memory.used","--format=csv,noheader,nounits"],
                                          timeout=5).splitlines()[0])
    except (OSError,ValueError,subprocess.SubprocessError):
        return None


def sample(stop: Event, stats: list) -> None:
    while not stop.is_set():
        total,free=memory()
        stats.append((total-free,gpu()))
        stop.wait(1)


def run(profile: str) -> None:
    if profile not in ("0","1","2","2m","3","3m"):
        raise ValueError("unknown benchmark")
    idx=int(profile[0])
    if idx>=2 and os.getenv("DAW_GPU_BENCHMARK")!="1":
        raise PermissionError("Đã tạm dừng benchmark GPU trên máy này.")
    tag=MODELS[max(idx-1,0)]
    if idx>=2:
        from .gpu57 import guarded
        with guarded(tag) as client:
            measure(profile,idx,tag,client)
    else:
        measure(profile,idx,tag,LocalOllama(cpu_only=idx==1))


def measure(profile: str,idx: int,tag: str,client: LocalOllama) -> None:
    dense=profile.endswith("m")
    local=bool(idx)
    report={"seed":SEED,"profile":profile,"catalog":kb.active(kb.DEFAULT)}
    if local:
        client._require_local(tag)
        row=next(m for m in client._request("/api/tags")["models"] if m["name"]==tag)
        report.update(tag=tag,runtime=client._request("/api/version"),digest=row["digest"],
                      size=row["size"],details=row["details"])
        if idx>1 and row["details"]["quantization_level"]!="Q4_K_M":
            raise ValueError("wrong quantization")
    target=Path(os.environ["DAW_RUN"])/(profile+".json")
    results=[]
    stop=Event()
    stats=[]
    bg=Thread(target=sample,args=(stop,stats),daemon=True)
    bg.start()
    lookup=hybrid.search
    retrieval=[]
    def timed(*args,**kwargs):
        start=perf_counter()
        try:
            return lookup(*args,**kwargs)
        finally:
            retrieval.append(perf_counter()-start)

    def ask(text: str,expected: str,action: str="teach",prev=None):
        if client.cancelled:
            raise InterruptedError("GPU guard")
        q=Question(question=text,local=local,model=tag,device="cpu" if idx==1 else "auto",
                   daw="FL Studio",rerank=dense,previous=prev.topic if prev else "",
                   marker=prev.listen_window if prev else [],conversation=prev.conversation if prev else None)
        start=perf_counter()
        retrieval.clear()
        client.timings.clear()
        a=coach(q,client=client)
        seconds=perf_counter()-start
        sid=a.sources[0].id.partition(":")[0] if a.sources else "-"
        p=a.conversation.composition if a.conversation else None
        correct=(bool(p and f"{p.key}:{p.bars}:{p.tempo}"==expected) if action=="compose" else
                 a.first_song and expected in a.summary if action=="project" else
                 a.scope=="missing" if action=="clarify" else sid==expected)
        results.append(dict(ok=bool(correct and not a.observations),time=seconds,
                            retrieval=sum(retrieval),ranked="MiniLM" in a.retrieval,model=a.model_id,
                            fallback=bool(a.fallback),timings=list(client.timings),placement=client.placement))
        return a

    rows=cases()
    with patch.object(hybrid,"search",timed):
        for i,r in enumerate(rows):
            a=ask(r["first"],r["expected"])
            if i<10 or i>=40:
                ask(r["followup"],r["next"],prev=a)
            if i%10==0:
                print(profile,i,flush=True)
        for text,action,target_value in EXTRA:
            ask(text,target_value,action)
    structured=[]
    if local:
        for text,action,_ in EXTRA+[(x["first"],"teach","") for x in rows[:5]]:
            if client.cancelled:
                raise InterruptedError("GPU guard")
            try:
                data=client._post("/api/chat",{"model":tag,"stream":False,"format":SCHEMA,
                     "options":{"temperature":0,"num_predict":48},
                     "messages":[{"role":"system","content":"Classify: compose chords, project complete song, clarify ambiguous edit, limit missing file, teach theory or software. JSON action."},
                                 {"role":"user","content":text}]})
                structured.append(json.loads(data["message"]["content"])=={"action":action})
            except (OSError,KeyError,ValueError):
                structured.append(None)
    stop.set()
    bg.join()
    times=sorted(x["time"] for x in results[1:])
    calls=[t for r in results for t in r["timings"]]
    report.update(n=len(results),matched=sum(x["ok"] for x in results),
        verified=sum(bool(x["model"]) for x in results),fallback=sum(x["fallback"] for x in results),
        ranked=sum(x["ranked"] for x in results),calls=len(calls),structured=sum(x is True for x in structured),
        structured_total=len(structured),errors=structured.count(None),cancelled=0,
        cold=results[0]["time"],p50=times[ceil(len(times)*.5)-1],p95=times[ceil(len(times)*.95)-1],
        load=sum(t["load_duration"] for t in calls)/1e9,
        inference=sum(t["eval_duration"]+t["prompt_eval_duration"] for t in calls)/1e9,
        retrieval=sum(x["retrieval"] for x in results),baseline_mib=stats[0],
        peak_mib=[max((x for x in col if x is not None),default=None) for col in zip(*stats)],
        placement=client.placement)
    target.write_text(json.dumps(dict(summary=report,results=results,structured=structured),indent=2),encoding="utf8")
    print(json.dumps(report),flush=True)
    if local and not calls or dense and not report["ranked"]:
        raise RuntimeError("unverified profile")


if __name__=="__main__":
    if os.getenv("DAW_GPU_BENCHMARK")!="1" and any(v not in ("0","1") for v in sys.argv[1:]):
        raise SystemExit("Đã tạm dừng benchmark GPU, chưa chạy phép đo nào.")
    for value in sys.argv[1:]:
        run(value)
