"""Compile original quarantine items. No user files, no training authorization."""
from __future__ import annotations

from collections import Counter
from io import BytesIO
import json
import math
import os
from pathlib import Path
from typing import Iterator

import mido
import numpy as np
from scipy.io import wavfile

from api.turn36 import Composition, Conversation, continue_turn
from coach import knowledge as kb
from coach.decisions58 import interpret
from coach.practice_score import Score,Note
from .batch57 import Example,clean_example
from .prepare40 import Measurement
from .store59 import publish
from .warehouse59 import envelope


def lines(kind: str) -> Iterator[list[str]]:
    path=Path(__file__).with_name(kind+"60.tsv")
    for s in path.read_text("utf8").splitlines():
        if s.strip():
            yield s.split("|")


def measure(key: str) -> tuple[float,str,str,bytes]:
    if key in {"gate","anticipation","span","accent"}:
        score={
            "gate":Score(120,1,(Note(0,360,60),),("C",)),
            "anticipation":Score(100,1,tuple(Note(456,240,n) for n in (50,53,57)),("Dm",)),
            "span":Score(80,1,tuple(Note(0,480,n) for n in (60,67,74)),("Cadd9",)),
            "accent":Score(144,1,(Note(480,60,38,104,9),Note(1440,60,38,83,9)),("Snare",))
        }[key]
        raw=score.midi()
        time=0.
        starts=[]
        for event in mido.MidiFile(file=BytesIO(raw)):
            time+=event.time
            if event.type=="note_on" and event.velocity:
                starts.append((time,event.note,event.velocity))
            if event.type=="note_off":
                end=time
        pitches=[x[1] for x in starts]
        value={"gate":end*1000,"anticipation":1000*starts[0][0]-600,
               "span":max(pitches)-min(pitches),"accent":starts[-1][2]-starts[0][2]}[key]
        return value,f"SMF 480 PPQ, {score.bpm} BPM, MIDI note on và off","Ô 1, bốn phách đen",raw
    rate=16000
    t=np.arange(rate)/rate
    a=.25*np.cos(2*np.pi*220*t)
    impulse=np.zeros_like(t)
    impulse[:32]=.15
    signals={"offset":a+.04,"balance":np.c_[a,a/2],"mono":np.c_[a,-a],
             "gap":a*(t<.75),"pitch":.1*np.sin(2*np.pi*442*t),
             "lag":np.c_[impulse,np.roll(impulse,480)],"peak":a*2,"tail":a*np.where(t<.5,1,.25)}
    out=BytesIO()
    wavfile.write(out,rate,signals[key].astype("<f4"))
    sr,signal=wavfile.read(BytesIO(out.getvalue()))
    x=signal.astype(float)
    def rms(array: np.ndarray) -> float:
        return float(np.sqrt(np.mean(array**2)))
    match key:
        case "offset": value=float(x.mean())
        case "balance": value=20*math.log10(rms(x[:,0])/rms(x[:,1]))
        case "mono":
            if min(rms(x[:,0]),rms(x[:,1]))<=0:
                raise ValueError("silent control")
            value=rms(x.mean(axis=1))
        case "gap": value=(len(x)-np.flatnonzero(x)[-1]-1)*1000/sr
        case "pitch": value=int(abs(np.fft.rfft(x)).argmax())*sr/len(x)
        case "lag": value=(np.flatnonzero(x[:,1])[0]-np.flatnonzero(x[:,0])[0])*1000/sr
        case "peak": value=20*math.log10(np.max(abs(x)))
        case "tail": value=20*math.log10(rms(x[sr//2:])/rms(x[:sr//2]))
        case _: raise ValueError("unknown signal")
    window="0–1 s, hai nửa chia ở 0,5 s" if key=="tail" else "0–1 s"
    return float(value),f"WAV float32, {sr} Hz, {'stereo' if x.ndim==2 else 'mono'}",window,out.getvalue()


def examples() -> Iterator[Example]:
    def item(kind: str,row: list[str],i: int,**kw: object) -> Example:
        uid=f"local-60-{kind}-{i:02}"
        return Example(source_set="original",lesson=uid,author="Codex",project=uid,family=uid,provenance=uid,
                       revision=kb.digest(row),source_revision=kb.digest(row),level="new",genre=row[0],
                       references=[],origin="Bản thảo nguyên tác 6.0 trên PC",task=kind,**kw)
    for i,row in enumerate(lines("intents"),1):
        style,key,mode,bars,bpm,q,newkey,newmode,newbars,newbpm,newstyle,action=row
        base=Composition(style=style,key=key,mode=mode,bars=int(bars),tempo=int(bpm))
        expected=Composition(style=newstyle,key=newkey,mode=newmode,bars=int(newbars),tempo=int(newbpm))
        turn=continue_turn(q,"",Conversation(subject="compose",composition=base),"","FL Studio")
        decision=interpret(q,base.model_dump())
        if action in {"key","tempo","bars"}:
            if turn.clarify!=action or action not in decision.ambiguous or expected!=base:
                raise ValueError(f"clarify {i}")
        elif turn.plan!=expected or decision.action!=("change" if action=="-" else action):
            raise ValueError(f"intent {i}")
        yield item("intent",row,i,request=q,goal="Đọc thao tác trên vòng đang mở",readings=[],
                   before=base.model_dump(),proposed_answer=decision.model_dump_json(),
                   limit="Chỉ đề xuất, không tự chỉnh dự án.",recheck="Kiểm thông số trước và sau, giữ vòng nếu mơ hồ.")
    for i,row in enumerate(lines("lessons"),1):
        genre,q,goal,why,first,check,practice,limit=row
        yield item("teaching",row,i,request=q,goal=goal,readings=[],recheck=check,limit=limit,
                   proposed_answer=" ".join([why,first,check,practice,limit]))
    for i,row in enumerate(lines("reviews"),1):
        genre,key,q,metric,target,unit,hypothesis,first,check,limit=row
        value,method,window,raw=measure(key)
        if not math.isclose(value,float(target),abs_tol=.00005):
            raise ValueError(f"measurement {i}")
        reading=Measurement(criterion=metric,value=round(value,4),unit=unit,method=method,window=window)
        yield item("review",row,i,request=q,goal="Đối chiếu một thay đổi nghe được",readings=[reading],
                   proposed_answer=" ".join([f"{window} · {metric} {reading.value:g} {unit}.",hypothesis,first,check,limit]),
                   recheck=check,limit=limit)


def rows() -> Iterator[dict]:
    for item in examples():
        if not clean_example(item):
            raise ValueError("quarantine check "+item.lesson)
        obj=item.model_dump(exclude_none=True)
        yield envelope(dict(key=item.lesson,state="quarantine",internal=False,candidate=obj,
                            source=item.provenance,digest=kb.digest(obj)))


if __name__=="__main__":
    target=Path(os.environ["DAW_RUN"])/"original"
    meta=publish(target,"candidates",rows(),source="original-60")
    print(json.dumps(dict(total=meta["total"],digest=meta["digest"],approved=0,train=0)))
