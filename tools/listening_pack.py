"""Reproducible original classroom sketches and blinded, unfilled review forms."""
import argparse
import csv
import json
from pathlib import Path
import random

import numpy as np
import soundfile as sf

from api.coaching import coach
from api.mix_coach import Question

RATE=16000
SCORES={
 "R&B": [(84,[57,60,64,67,71],[0,3,7,10,14]),(92,[50,57,60,65],[0,6,9,13]),
         (78,[53,57,60,64,67],[0,4,7,11,15]),(96,[55,59,62,69],[0,5,8,14])],
 "Trap":[(140,[45,52,60],[0,6,11,14]),(128,[48,55,58],[0,3,9,10,15]),
         (152,[41,48,56],[0,2,7,13]),(132,[46,53,61],[0,3,6,14])],
 "Pop":[(120,[60,64,67],[0,4,8,12]),(108,[55,62,71],[0,7,10,12]),
        (100,[57,64,72],[0,3,6,8,12]),(116,[53,60,69],[0,5,8,11,14])]
}


def compose(genre: str, variant: int) -> np.ndarray:
    bpm,notes,kicks=SCORES[genre][variant]
    rng=np.random.default_rng(3300+list(SCORES).index(genre)*4+variant)
    samples=np.zeros(8*RATE)
    step=15/bpm
    def add(start: float, length: float, midi: float, level: float, sound: str) -> None:
        i=round(start*RATE)
        if i>=len(samples):
            return
        block=samples[i:i+round(RATE*length)]
        t=np.arange(len(block))/RATE
        hz=440*2**((midi-69)/12)
        phase=2*np.pi*hz*t
        if sound=="kick":
            tone=np.sin(phase+6*(1-np.exp(-90*t)))
        elif sound=="hat":
            tone=np.diff(rng.normal(size=len(t)+1))*.32
        else:
            tone=np.sin(phase)+.21*np.sin(2*phase)
        block+=level*tone*np.exp(-4*t/length)*np.minimum(1,t*500)*np.minimum(1,(length-t)*100)
    for k in range(int(8/step)+1):
        bar,n=divmod(k,16)
        t=k*step
        shift=[0,-5,3,-2][(bar+variant)%4]
        if n in kicks:
            add(t,.23,32,.28,"kick")
            add(t+(.025 if genre=="R&B" else 0),step*(5 if genre=="Trap" else 3),notes[0]+shift-12,.19,"bass")
        if n%(1 if genre=="Trap" else 2)==0:
            add(t+(.022 if genre=="R&B" and n%4 else 0),.06,0,.065 if n%4 else .1,"hat")
        if n in ([0,7,11] if genre=="R&B" else [0,8] if genre=="Pop" else [2,10]):
            for j,m in enumerate(notes):
                add(t+j*.009,step*6,m+shift,.065,"keys")
        if n%4==variant:
            add(t,step*2,notes[(k//4+variant)%len(notes)]+12,.075,"lead")
    return samples


def make(root: Path, index: Path) -> None:
    root.mkdir(parents=True,exist_ok=False)
    rng=random.Random(3301)
    mapping={}
    order=[]
    for genre in SCORES:
        for variant in range(4):
            name=genre.replace("&","")+"-"+str(variant+1)
            d=root/name
            d.mkdir()
            signal=compose(genre,variant)
            stereo=np.column_stack((signal,signal))
            bad=stereo.copy()
            bad[4*RATE:9*RATE//2,1]*=-1
            for label,x in [("A",bad),("B",stereo)]:
                sf.write(d/(label+".wav"),x,RATE,subtype="PCM_16")
            a,b=[(d/(label+".wav")).read_bytes() for label in "AB"]
            levels=["new","deep"]
            rng.shuffle(levels)
            mapping[name]=levels
            order.append(name)
            for i,level in enumerate(levels,1):
                result=coach(Question(question="Kiểm tra mono từ 4 đến 4,5 giây",genre=genre,level=level,aligned=True),a,b,root=index)
                if result.listen_window!=[4.,4.5] or not result.observations:
                    raise ValueError(name)
                details=[f"{o.metric} {o.value:.6g} {o.unit}" for o in result.observations if o.value is not None]
                (d/f"hint-{i}.txt").write_text("\n".join([genre+" · Mục tiêu giữ âm khi gộp loa trong 4–4,5 s",
                    result.summary,result.explanation,*details,result.next_action,result.verify,result.reflection,
                    *result.limitations]),"utf8")
    (root/"organizer-only.json").write_text(json.dumps(mapping,indent=2),"utf8")
    for who in (1,2):
        rng.shuffle(order)
        with (root/f"listener-{who}.csv").open("x",encoding="utf-8-sig",newline="") as file:
            sheet=csv.writer(file)
            sheet.writerow(["Bài","Gợi ý","Đúng bằng chứng","Hữu ích","Rõ cho người mới","Làm được trong FL","Phù hợp ý đồ","Có thể gây hiểu sai","Ghi chú"])
            for name in order:
                for hint in ([1,2] if who==1 else [2,1]):
                    sheet.writerow([name,hint]+[""]*7)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--index",required=True,type=Path)
    args=parser.parse_args()
    make(args.output,args.index)
