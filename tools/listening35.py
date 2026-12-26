"""Local listening probes for reviewers. No user recordings or auto-filled scores."""
import argparse
import csv
import json
from pathlib import Path
import random

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

from api.coaching import coach
from api.mix_coach import Question
from tools.listening_pack import RATE, SCORES, compose

PROBES={
    "mono":"Kiểm tra mono từ 4 đến 4,5 giây",
    "level":"So mức RMS của hai bản",
    "peak":"Kiểm tra đỉnh mẫu của hai bản",
    "bass":"Kiểm tra dải trầm của hai bản",
}
UNITS={"mono":"RMS mono 4–4,5 s (FS)","level":"RMS (dBFS)","peak":"Peak (dBFS)",
       "bass":"Tỉ trọng FFT 20–250 Hz (%), chỉ đối chiếu chiều thay đổi với Welch"}


def pair(genre:str,variant:int,scope:str) -> tuple[np.ndarray,np.ndarray]:
    raw=compose(genre,variant)
    x=raw*(.55/np.max(np.abs(raw)))
    original=np.column_stack((x,x))
    altered=original.copy()
    if scope=="mono":
        altered[4*RATE:9*RATE//2,1]*=-1
    elif scope=="level":
        altered*=.5
    elif scope=="peak":
        # Hard limit the loudest samples, then restore programme RMS for audition.
        np.clip(altered,-.14,.14,out=altered)
        altered*=np.linalg.norm(original)/np.linalg.norm(altered)
    elif scope=="bass":
        sos=butter(2,220,btype="highpass",fs=RATE,output="sos")
        altered=.5*original+.5*sosfiltfilt(sos,original,axis=0)
        altered*=np.linalg.norm(original)/np.linalg.norm(altered)
    else:
        raise ValueError(scope)
    scale=min(1.,.8/np.max(np.abs(altered)))
    return original*scale,altered*scale


def reference(path:Path,scope:str) -> float:
    """Independent sample checks on the written PCM, not a Coach result."""
    x,rate=sf.read(path,always_2d=True)
    if rate!=RATE or x.shape!=(8*RATE,2) or np.max(np.abs(x))>=1:
        raise ValueError("Unexpected export")
    if scope=="mono":
        mono=x[4*rate:9*rate//2].mean(axis=1)
        return float(np.linalg.norm(mono)/np.sqrt(len(mono)))
    if scope=="level":
        return float(20*np.log10(np.linalg.norm(x)/np.sqrt(x.size)))
    if scope=="peak":
        return float(20*np.log10(np.max(np.abs(x))))
    bins=np.abs(np.fft.rfft(x[:,0]))**2
    bins[0]=0
    bins[-1]*=.5  # Nyquist has no mirrored bin.
    return float(100*bins[8*20:8*250].sum()/bins[8*20:].sum())


def make(root:Path,index:Path) -> None:
    root.mkdir(parents=True,exist_ok=False)
    public=root/"listen"
    public.mkdir()
    rng=random.Random(350012)
    key={}
    cases=list(range(1,13))
    rng.shuffle(cases)
    # Balance both within genre and across the three versions of each probe.
    assignments=[list("AABB"),list("BBAA"),list("ABBA")]
    columns=list(range(4))
    rng.shuffle(columns)
    rng.shuffle(assignments)
    for g,genre in enumerate(SCORES):
        assignment=[assignments[g][col] for col in columns]
        for i,scope in enumerate(PROBES):
            variant=(i+g)%4
            name=f"take-{cases.pop():02d}"
            d=public/name
            d.mkdir()
            original,altered=pair(genre,variant,scope)
            modified=assignment[i]
            files={s:d/(s+".wav") for s in "AB"}
            for label,path in files.items():
                sf.write(path,altered if label==modified else original,RATE,subtype="PCM_16")
            expected={s:reference(p,scope) for s,p in files.items()}
            if not expected[modified]<expected["B" if modified=="A" else "A"]:
                raise ValueError("Control did not change "+name)
            levels=["new","deep"]
            rng.shuffle(levels)
            key[name]=dict(genre=genre,scope=scope,variant=variant,modified=modified,
                           levels=levels,reference=expected,unit=UNITS[scope])
            a,b=[files[label].read_bytes() for label in "AB"]
            for number,level in enumerate(levels,1):
                response=coach(Question(question=PROBES[scope],genre=genre,level=level,aligned=True),a,b,root=index)
                if response.scope!=scope or not response.observations or not response.limitations:
                    raise ValueError((name,scope,response.scope))
                measured={r.id:r.value for r in response.observations if r.value is not None}
                if scope=="bass":
                    # Compare low-band direction only. The two spectral estimators differ.
                    low={s:sum(v for k,v in measured.items() if k.startswith(s+".")) for s in "AB"}
                    if not (low["A"]-low["B"])*(expected["A"]-expected["B"])>0:
                        raise ValueError("Band direction "+name)
                else:
                    metric="rms" if scope=="level" else scope
                    for label in "AB":
                        if abs(measured[label+"."+metric]-expected[label])>1e-5:
                            raise ValueError("Measurement "+name)
                details=[f"{o.metric} {o.value:.6g} {o.unit}" for o in response.observations if o.value is not None]
                lines=[genre+" · "+PROBES[scope],response.summary,response.explanation,*details,
                       response.next_action,response.verify,response.reflection,*response.limitations]
                (d/f"hint-{number}.txt").write_text("\n".join(s for s in lines if s),"utf8")
    (root/"organizer-only.json").write_text(json.dumps(key,ensure_ascii=False,indent=2),"utf8")
    (public/"README.txt").write_text(
        "Đây là đoạn nhạc tổng hợp có kiểm soát. Dùng phiếu riêng, giữ mức nghe dễ chịu. "
        "Nghe A rồi B khi chưa đọc gợi ý. Ghi mốc và thay đổi nghe được trước khi đọc từng gợi ý theo thứ tự phiếu. "
        "Với câu hỏi mono, nghe thêm khi gộp hai kênh. Đánh dấu đạt, chưa đạt hoặc chưa rõ ở từng cột. "
        "Hai gợi ý có thể giống nhau. Không bắt buộc chọn bản hay hơn. Không ghi thông tin nhận dạng.","utf8")
    for who in (1,2):
        order=sorted(key)
        rng.shuffle(order)
        with (public/f"listener-{who}.csv").open("x",encoding="utf-8-sig",newline="") as f:
            sheet=csv.writer(f)
            sheet.writerow(["Bài","Gợi ý","Nghe được gì trước khi đọc","Đúng số đo","Đúng nhạc lý","Dễ hiểu",
                            "Làm được trong FL","Phù hợp thể loại","Giới hạn rõ","Ghi chú"])
            for name in order:
                for hint in ([1,2] if who==1 else [2,1]):
                    sheet.writerow([name,hint]+[""]*8)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--output",required=True,type=Path)
    cli.add_argument("--index",required=True,type=Path)
    args=cli.parse_args()
    make(args.output,args.index)
