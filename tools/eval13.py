"""Offline PC evaluation. Run this driver with the candidate or archived Python packages."""
from __future__ import annotations
import argparse
import csv
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import random
import statistics
import time

import mido
import numpy as np
import soundfile as sf

from api.coaching import coach,Question
from api.mix_coach import measure
from coach import knowledge as kb,studio_review,onsets,audio
from coach.evidence12 import MetricPair
from coach.intent import fold

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/"docs/v13"
MODES=("original","00","10","01","11")
INIT="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM"


def cases() -> list[list[str]]:
    raw=(ROOT/"tools/hold13.txt").read_text("utf8")
    info=json.loads((DOC/"manifest.json").read_bytes())
    if hashlib.sha256(raw.encode()).hexdigest()!=info["sha256_lf"]:
        raise ValueError("frozen case list")
    rows=[r.split("|") for r in raw.splitlines()]
    if len(rows)!=240 or len(set(r[2] for i,r in enumerate(rows) if not 170<=i<210))!=200:
        raise ValueError("count or duplicate")
    return rows


def readings(kind: str, field: str, fixture: str, seed: int) -> dict:
    if kind=="pair":
        rule,target,left,right,unit=fixture.split(",")
        pair=MetricPair(id="f",finding="test",region="bar1",revision="r",criterion="fixed",
            unit=unit,a=float(left),b=None if rule=="absent" else float(right),
            rule="describe" if rule=="describe" else "target",target=float(target))
        direction=pair.direction(revision="other" if rule=="revision" else "r",
            unit="s" if rule=="unit" else unit,aligned=rule not in ("region","level"))
        return dict(ok=direction==field,measured=direction,wrong_direction=direction in ("closer","farther") and field!=direction)
    buf=BytesIO()
    if kind=="midi":
        goal=int(fixture)
        ppq=goal if field=="ppq" else 480
        tempo=round(60000000/(goal if field=="tempo" else 120))
        tick=goal if field=="tick" else ppq+(goal if field=="offset" else 0)
        msg=mido.MidiFile(type=0,ticks_per_beat=ppq)
        track=msg.add_track()
        track.extend([mido.MetaMessage("set_tempo",tempo=tempo),mido.MetaMessage("time_signature"),
            mido.Message("note_on",channel=9,note=36,velocity=90),mido.Message("note_off",channel=9,note=36,time=12),
            mido.Message("note_on",channel=1,note=43,time=tick-12,velocity=goal if field=="velocity" else 83),
            mido.Message("note_off",channel=1,note=43,time=ppq//2)])
        msg.save(file=buf)
        raw=buf.getvalue()
        p,t,events=onsets.bass_kick(raw)
        hit=studio_review.grid(raw,43,1,0,0)[0]
        actual=dict(tempo=60000000/t,ppq=p,tick=next(iter(events[1,43])),offset=hit.delta*p*1000/t,
                    velocity=hit.velocity)[field]
        return dict(ok=abs(goal-actual)<= (.001 if field=="tempo" else 1e-9),measured=actual)
    rate=int(fixture) if field=="silence" else 48000
    x=np.arange(2*rate)/rate
    y=np.zeros_like(x)
    if field in ("tone","dual"):
        for i,hz in enumerate(fixture.split(",")):
            y+=.2/(i+1)*np.sin(2*np.pi*int(hz)*x)
    if field=="clip":
        y[np.random.default_rng(seed).choice(len(x),int(fixture),replace=False)]=-1
    if field=="peak":
        y[seed%len(x)]=float(fixture)
    sf.write(buf,y,rate,format="WAV",subtype="PCM_24")
    raw=buf.getvalue()
    if field in ("tone","dual"):
        query="Đo hai đỉnh phổ" if field=="dual" else "Đo đỉnh phổ chi tiết"
        result=measure(Question(question=query,guided=True,daw="FL Studio"),raw,b"",0,None)
        values=sorted(s.value for s in result.observations if s.unit=="Hz")
        expected=sorted(map(float,fixture.split(",")))
        return dict(ok=len(values)==len(expected) and all(abs(x-y)<=1 for x,y in zip(values,expected)),measured=values)
    r=audio.analyze(raw)
    if field=="silence":
        return dict(ok=r.rms==r.peak==0 and r.lufs is None and r.rate==rate,measured=r.rms)
    actual=r.peak if field=="peak" else r.rail_hits
    return dict(ok=abs(actual-float(fixture))<.0001,measured=actual)


def ask(prompt: str, prior=None):
    return coach(Question(question=prompt,guided=True,daw="FL Studio",rerank=False,
        conversation=prior.conversation if prior else None, previous=prior.topic if prior else "",
        symbol=prior.symbol if prior else ""),root=kb.DEFAULT)


def evaluate(i: int,kind: str,rule: str,prompt: str) -> dict:
    if 171<=i<=210:
        return dict(group="measure",task=kind+"."+rule,**readings(kind,rule,prompt,i+13001))
    if 131<=i<=170:
        first=ask(INIT)
        a=ask(prompt,first)
        before=first.conversation
        state=a.conversation
        after=state.composition if state else None
        stable=state==before
        if kind=="undo":
            ok=bool(after and after!=before.composition and state.undo==before.composition and
                    getattr(after,rule)!=getattr(before.composition,rule) and
                    ask("Hoàn tác",a).conversation.composition==before.composition)
        elif kind=="preview":
            ok=bool(stable and a.preview_revision and a.clips and all(c.revision==a.preview_revision for c in a.clips)
                and str(rule)+" BPM" in a.summary)
        elif kind=="keep":
            ok=bool(stable and not a.clips and not a.preview_revision)
        else:
            ok=bool(state and after==before.composition.model_copy(update={kind:int(rule) if rule.isdigit() else rule})
                and state.undo==before.composition and not a.preview_revision)
        return dict(group="dialogue",task=kind,ok=ok,changed_against_will=bool(kind in ("keep","preview") and
            after and after!=before.composition),lost_state=not after)
    a=ask(prompt)
    ids=[s.id.partition(":")[0] for s in a.sources]
    shown=" ".join([a.summary,a.next_action,a.explanation,a.verify,a.practice,a.reflection,*a.limitations,
                    *(s.note for s in a.sources)])
    if i>210:
        abstain=a.scope=="missing" and not (a.observations or a.clips or a.sources)
        return dict(group="abstain",task=kind,ok=bool(abstain),sources=ids)
    required={"fl-"+n for n in kind.split(",")}
    hit=len(required.intersection(ids[:3]))
    top=bool(ids and ids[0] in required)
    covered=required<=set(ids[:4])
    denied=bool(i>80 and rule and fold(rule) in fold(shown))
    cue=i>80 or fold(rule) in fold(a.next_action)
    valid=bool(a.next_action and a.verify and a.limitations and a.scope!="missing")
    action=bool(cue and top and valid)
    return dict(group="single" if i<=80 else "multi",task=kind,ok=action and covered and not denied,
                top1=top,recall3=hit,total=len(required),covered=covered,first_action=action,forbidden=denied,
                ask=a.scope=="missing",sources=ids)


def interval(n: int,total: int) -> list[float]:
    z=1.96
    p=n/total
    e=z*math.sqrt(p*(1-p)/total+z*z/(4*total**2))
    return [round((p+z*z/(2*total)+s*e)/(1+z*z/total),4) for s in (-1,1)]


def run(mode: str, folder: Path) -> None:
    import subprocess
    flags="00" if mode=="original" else mode
    os.environ.update(DAW_AGENT12=flags[1],DAW_GRAPH12=flags[0],DAW_LESSON13="0")
    rows=cases()
    kb.build(kb.DEFAULT)
    order=list(range(240))
    random.Random(13001).shuffle(order)
    results=[]
    for idx in order:
        start=time.perf_counter()
        values=evaluate(idx+1,*rows[idx])
        values.update(id=idx+1,ms=round((time.perf_counter()-start)*1000,2))
        results.append(values)
    rss=int(subprocess.check_output(["powershell.exe","-NoProfile","-Command",
        f"(Get-Process -Id {os.getpid()}).WorkingSet64"],text=True))
    record=dict(mode=mode,cold=results[0]["ms"],rss_mib=round(rss/(2**20),1),rows=results)
    (folder/(mode+".json")).write_text(json.dumps(record,ensure_ascii=False,indent=2),"utf8")
    print(mode,len(results),flush=True)


def summary(folder: Path) -> None:
    report={}
    rows={}
    for mode in MODES:
        raw=json.loads((folder/(mode+".json")).read_bytes())
        values=raw.pop("rows")
        hot=sorted(r["ms"] for r in values[1:])
        raw.update(p50=statistics.median(hot),p95=hot[math.ceil(.95*len(hot))-1])
        rows[mode]={r["id"]:r for r in values}
        for group in ("single","multi","dialogue","measure","abstain"):
            part=[r for r in values if r["group"]==group]
            data={k:sum(int(r.get(k,0)) for r in part) for k in ("ok","top1","recall3","total","covered","first_action",
                "forbidden","ask","changed_against_will","lost_state","wrong_direction") if k in part[0] or k=="wrong_direction" and group=="measure"}
            data.update(n=len(part),wilson95=interval(data["ok"],len(part)))
            for ref in dict.fromkeys(["original","00","10"]):
                if ref not in rows or ref==mode:
                    continue
                old=rows[ref]
                data[ref]=dict(gained=sum(r["ok"] and not old[r["id"]]["ok"] for r in part),
                               lost=sum(not r["ok"] and old[r["id"]]["ok"] for r in part))
            raw[group]=data
        report[mode]=raw
        print(mode,[raw[k]["ok"] for k in ("single","multi","dialogue","measure","abstain")])
    destination=DOC if folder.parent.name=="ev13a" else folder
    (destination/"evaluation.json").write_text(json.dumps(report,indent=2)+"\n","utf8")
    with (destination/"cases.csv").open("w",encoding="utf8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(["id","group","task",*MODES])
        for i in range(1,241):
            a=rows["original"][i]
            writer.writerow([i,a["group"],a["task"],*["PASS" if rows[m][i]["ok"] else "FAIL" for m in MODES]])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=(*MODES,"summary"))
    p.add_argument("folder",type=Path)
    args=p.parse_args()
    if os.getenv("GEMINI_API_KEY") or not os.getenv("DAW_RUN"):
        raise SystemExit("offline child only")
    args.folder.mkdir(exist_ok=True,parents=True)
    if args.mode=="summary":
        summary(args.folder)
    else:
        run(args.mode,args.folder)
