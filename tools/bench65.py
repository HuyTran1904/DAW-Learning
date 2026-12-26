"""Replay fixed, open PC controls via the real coach. Never use student sessions."""
from collections import Counter
from hashlib import sha256
from math import ceil
import os
from pathlib import Path
from time import perf_counter
from api.coaching import Question,coach
from coach.runtime40 import MODELS
from coach.tutor import LocalOllama
from .dev65 import chains
from .store59 import data


def bench(local: bool) -> tuple[dict,list[dict]]:
    client=LocalOllama(cpu_only=True)
    questions=list(chains())
    if local:
        client._require_local(MODELS[0])
    rows=[]
    totals=Counter()
    correct=Counter()
    for i,(kind,steps) in enumerate(questions):
        state=None
        previous=""
        ok=True
        totals[kind]+=1
        for j,(text,target,act) in enumerate(steps):
            client.timings.clear()
            started=perf_counter()
            a=coach(Question(question=text,conversation=state,previous=previous,daw="FL Studio",
                       local=local,device="cpu",model=MODELS[0],rerank=False),client=client)
            duration=perf_counter()-started
            state=a.conversation
            previous=a.topic
            current=state.composition.model_dump() if state and state.composition else None
            played=bool(a.clips)
            asked=a.scope=="missing"
            good=(current==target and state.subject=="compose" and played==(act=="play") and asked==(act=="ask")
                  and (act!="play" or len(a.clips)==2 and all(c.midi for c in a.clips)))
            rows.append(dict(i=i,j=j,kind=kind,act=act,ok=good,wrong_state=current!=target,missing=current is None,
                    asked=asked,played=played,calls=len(client.timings),fallback=bool(a.fallback),route=a.routing,
                    seconds=duration))
            ok=ok and good
        correct[kind]+=int(ok)
    times=sorted(r["seconds"] for r in rows)
    return dict(dialogues=len(questions),correct=sum(correct.values()),by_type=dict(correct),counts=dict(totals),
        digest=sha256(data(questions)).hexdigest(),turns=len(rows),turn_ok=sum(r["ok"] for r in rows),
        missed=sum(r["missing"] for r in rows),false_play=sum(r["played"] and r["act"]!="play" for r in rows),
        wrong_state=sum(r["wrong_state"] for r in rows),denied_errors=sum(not r["ok"] and r["act"]=="deny" for r in rows),
        asked=sum(r["act"]=="ask" and r["ok"] for r in rows),ask_n=sum(r["act"]=="ask" for r in rows),
        calls=sum(r["calls"] for r in rows),fallbacks=sum(r["fallback"] for r in rows),routes=Counter(r["route"] for r in rows),
        p50=times[ceil(.50*len(times))-1],p95=times[ceil(.95*len(times))-1]),rows


if __name__=="__main__":
    out=Path(os.environ["DAW_RUN"])
    baseline=None
    for mode in (["offline","local"] if os.getenv("CHECK_SMALL_MODEL")=="1" else ["offline"]):
        report,rows=bench(mode=="local")
        if baseline:
            report["fixed"]=sum(b["ok"] and not a["ok"] for a,b in zip(baseline,rows,strict=True))
            report["broke"]=sum(a["ok"] and not b["ok"] for a,b in zip(baseline,rows,strict=True))
        baseline=rows
        (out/(mode+".json")).write_bytes(data(dict(report=report,turns=rows)))
        print(mode,data(report).decode(),flush=True)
