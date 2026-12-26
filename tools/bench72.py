"""Open PC dialogues. Fault mode only verifies recovery, never counted as a real model."""
import os
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from api.coaching import Question,coach
from coach.tutor import LocalOllama
from .dev72 import chains
from .store59 import data


class Offline(LocalOllama):
    def _request(self,path:str,body:dict|None=None)->dict:
        raise ConnectionError("offline")


def bench(mode:str)->dict:
    questions=list(chains())
    client=(Offline if mode=="fault" else LocalOllama)(cpu_only=True)
    results=[]
    correct=0
    for group,steps in questions:
        state=None
        passed=True
        for text,target,act in steps:
            before=state
            start=perf_counter()
            a=coach(Question(question=text,conversation=state,daw="FL Studio",guided=True,
                    local=mode!="off",model="qwen3:4b-instruct-2507-q4_K_M",device="cpu",rerank=False),client=client)
            state=a.conversation
            current=state.composition.model_dump() if state and state.composition else {}
            play=act in {"solo","play","preview"}
            good=bool(current==target and state.subject=="compose" and (a.scope=="missing")==(act=="ask")
                      and len(a.clips)==(2 if play else 0) and all(c.midi for c in a.clips)
                      and bool(a.preview_revision)==(act=="preview")
                      and (act!="solo" or a.style_solo and a.style_focus==2)
                      and (act not in {"ask","deny","preview","keep"} or state==before))
            passed &= good
            results.append(dict(group=group,text=text,act=act,ok=good,state=current,expected=target,
                asked=a.scope=="missing",clips=len(a.clips),trace=a.inference.model_dump(),ms=round((perf_counter()-start)*1000,1)))
        correct+=int(passed)
    times=sorted(r["ms"] for r in results)
    report=dict(mode=mode,digest=sha256(data(questions)).hexdigest(),dialogues=len(questions),correct=correct,
        turns=len(results),passed=sum(r["ok"] for r in results),errors=Counter(r["group"] for r in results if not r["ok"]),
        false_play=sum(r["clips"]>0 and r["act"] not in {"solo","play","preview"} for r in results),
        denied_errors=sum(not r["ok"] and r["act"]=="deny" for r in results),
        calls=sum(r["trace"]["calls"] for r in results),status=Counter(r["trace"]["status"] for r in results),
        p50=times[len(times)//2],p95=times[(len(times)*95-1)//100])
    print(data(report).decode(),flush=True)
    (Path(os.environ["DAW_RUN"])/(mode+".json")).write_bytes(data(dict(report=report,turns=results)))
    return report


if __name__=="__main__":
    runs=[bench(mode) for mode in (["off","fault","local"] if os.getenv("DAW_LIVE")=="1" else ["off"])]
    raise SystemExit(int(any(r["correct"]<114 or r["denied_errors"] or r["false_play"] for r in runs)))
