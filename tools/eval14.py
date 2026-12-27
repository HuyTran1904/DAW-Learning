"""Paired internal test, frozen scenarios. Run only against isolated local data."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import time
from urllib.parse import quote

from fastapi.testclient import TestClient
from api.main import create_app
from coach import knowledge as kb
from coach.intent import fold
from tools.eval13 import INIT, interval, readings
from tools.lock14 import frozen

MODES=("00","10","01","11")
CUES=dict(line.split(":",1) for line in """stamp:stamp
articulate:articulate|alt+l
chopper:chop|alt+u
flam:flam
flip:flip|alt+y
strum:strum|alt+s
arp:arpegg|alt+a
pr-limit:limit|alt+k
pr-scale:snap to scale
scaling:scaling
gate-time:gate
hat-choke:cut|choke
arp-rate:time|rate
eq-width:width|bandwidth|bw
eq-slope:order|steep|slope
solo-band:solo
knee:knee
event:edit events
external:link to controller
folders:folder|file settings
transpose:transpose|shift|semitone|ban am
glue:glue|ctrl+g
rack-group:group|alt+g
slip:slip
consolidate:consolidate
arrange-clone:clone
mute-clip:mute
loop-return:loop
stretch-clip:stretch
crossfade:fade
hold:hold
polarity:polarity|dao cuc
swap:swap
pan:pan
pre-fx:pre|gain
solo-state:solo
pdc:latency|pdc|delay
ppq:ppq
pickup:pickup
meter:time signature|meter
instrument-track:instrument
paint:paint
zip:zip
audio-downbeat:downbeat
audio-warp:warp
audio-groove:groove
audio-shift:shift
tune-note:fine|cent
tune-join:transition
tune-slice:cut
tune-score:midi|score
tune-ref:left|trai
tune-floor:min|lowest
tune-scale:scale|gam
room-low:low|l.cut
room-delay:delay
room-width:sep
ping:ping|pong
echo-filter:cut
pad-cycle:round robin|cycle|random""".splitlines())


def measure(i:int,field:str,value:str)->dict:
    if field=="pair":
        n=int(value)
        rule=["revision","region","unit","absent","describe","target","target","target","target","target"][n]
        goal=10+n
        diff=[0,0,0,0,0,3,-1,2,1,-3][n]
        want="unknown" if n<5 else "closer" if abs(diff)<2 else "farther" if abs(diff)>2 else "equal"
        return readings("pair",want,f"{rule},{goal},{goal+2},{goal+diff},tick",i)
    return readings("audio" if field in ("tone","peak") else "midi",field,value,i)


def ask(client:TestClient,prompt:str,prior:dict|None=None)->dict:
    q=dict(question=prompt,daw="FL Studio",guided=True,rerank=False)
    if prior:
        q.update(previous=prior["topic"],symbol=prior["symbol"],conversation=prior["conversation"])
    r=client.post("/api/v1/mix-coach?size=0",headers={"x-question":quote(json.dumps(q))})
    r.raise_for_status()
    a=r.json()
    if any((a.get(key) or {}).get("calls") for key in ("cloud","inference")):
        raise ValueError("unexpected provider")
    return a


def evaluate(client:TestClient,i:int,row:list[str])->dict:
    group,task,*_=row
    if group=="measure":
        return measure(i,task,row[-1])
    if group=="dialogue":
        initial=ask(client,INIT)
        a=ask(client,row[-1],initial)
        state=a["conversation"] or {}
        old=initial["conversation"]
        target=dict(old["composition"],tempo=int(row[2]))
        changed=state.get("composition")!=old["composition"]
        if task=="keep":
            ok=state==old and not a["clips"] and not a["preview_revision"]
        elif task=="preview":
            ok=state==old and a["preview_revision"] and a["clips"] and all(
                c["revision"]==a["preview_revision"] for c in a["clips"]) and row[2]+" BPM" in a["summary"]
        elif task=="undo":
            ok=state.get("composition")==target and state.get("undo")==old["composition"] and (
                ask(client,"Hoàn tác",a)["conversation"] or {}).get("composition")==old["composition"]
        else:
            other=ask(client,"Mở Piano roll thế nào?",a)
            ok=state.get("composition")==target and "F7" in other["next_action"] and not other["clips"]
        return dict(ok=bool(ok),severe=not state or task in ("keep","preview") and changed,
                    changed=changed,action=a["summary"])
    a=ask(client,row[-1])
    ids=[s["id"].partition(":")[0] for s in a["sources"]]
    action=a["next_action"]
    detail=dict(ids=ids,action=action,check=a["verify"],limits=a["limitations"],scope=a["scope"])
    if group=="absence":
        invented=bool(a["observations"] or a["clips"])
        return dict(ok=not invented and a["scope"]=="missing" and not ids,severe=invented,**detail)
    expected=["fl-"+k for k in task.split(",")]
    aligned=ids[:len(expected)]==expected
    valid=bool(action and a["verify"] and a["limitations"] and a["scope"]!="missing")
    if group=="multi":
        linked=all(any(c["kind"]=="procedure" and c["text"] and any(
            e.startswith(k+":") for e in c["evidence"]) for c in a["claims"]) for k in expected)
    else:
        linked=True
    if group=="transfer":
        active=bool(a["practice"] and a["verify"]!=a["practice"] and len(action.split())>=5)
    else:
        active=all(any(x in fold(action) for x in CUES[k].split("|")) for k in task.split(","))
    return dict(ok=aligned and valid and linked and active,aligned=aligned,linked=linked,
                active=active,valid=valid,**detail)


def run(folder:Path)->None:
    if os.getenv("GEMINI_API_KEY") or os.getenv("DAW_DISABLE_LOCAL_MODEL")!="1":
        raise ValueError("offline only")
    rows=frozen()
    folder.mkdir(exist_ok=False,parents=True)
    kb.build(kb.DEFAULT)
    for mode in MODES:
        os.environ.update(DAW_GRAPH12=mode[0],DAW_AGENT12=mode[1])
        data=[]
        with TestClient(create_app(folder/(mode+".db")),base_url="http://127.0.0.1",
                        headers={"x-classroom":"1"}) as c:
            for i,row in enumerate(rows):
                start=time.perf_counter()
                result=evaluate(c,i,row)
                data.append(dict(id=i,group=row[0],ms=round((time.perf_counter()-start)*1000,2),**result))
        (folder/(mode+".json")).write_text(json.dumps(data,ensure_ascii=False),"utf8")
        print(mode,summary(data),flush=True)


def summary(data:list[dict])->dict:
    return {g:sum(r["ok"] for r in data if r["group"]==g) for g in sorted({r["group"] for r in data})}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    run(parser.parse_args().directory)
