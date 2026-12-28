"""Offline paired blind review. Never populate reviewer scores."""
from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import secrets
import random
from statistics import mean

from .teaching12 import Case
from .panel13 import CASES, EXTRA, HEADER, SLOTS, GROUPS, fingerprint, read, evaluate, kb

FORMAT="paired-pc14-v1"


def dump(file: Path, obj: object) -> None:
    with file.open("x",encoding="utf8") as f:
        json.dump(obj,f,ensure_ascii=False,indent=2)


def collect(path: Path) -> None:
    kb.build(kb.DEFAULT)
    cases=list(CASES)+EXTRA
    for kind,texts in {
        "voices":[
            "Câu bè R&B đang khô, em muốn thử độ nối bằng Articulate.",
            "Trên hợp âm bè phụ, cho em một bài thử với Fruity Phaser.",
            "NewTone làm sao vi chỉnh một nốt hát mà giữ nguyên hai nốt cạnh nó?",
            "Có thể suy velocity từ bản thu bè dạng WAV không?",
            "Từ câu hát trong NewTone em muốn chuyển sang MIDI rồi đảo ngang câu đó trong Piano roll.",
            "Em lỡ Ctrl A trong Piano roll lúc xếp bè, bỏ chọn sao?"
        ],
        "hats":[
            "Hi-hat Trap chìm quá thì em nghe thử gì trước?",
            "Mình muốn hi hat bớt chói mà tránh EQ.",
            "Cho em một bài thử với Quantizer Sensitivity để chỉnh nốt sát lưới.",
            "Đã gõ tay một đoạn nhưng quên ghi, làm sao lấy lại nốt MIDI vừa chơi?",
            "Chuyển riêng hi hat sang pattern mới, để clap ở lại.",
            "Đọc mức RMS từ MIDI trống được chứ?"
        ],
        "hook":[
            "Hạ lực đánh nốt đầu hook nhưng giữ nguyên tempo thì làm sao?",
            "Muốn lưu lại project có nốt MIDI của đoạn hook trong bản Trial.",
            "Cứ nhìn RMS là chọn được điệp khúc hay hơn à?",
            "Trong đoạn chuyển sang hook, cho em bài tập với Fruity Filter.",
            "Muốn gõ hook nhưng phím đàn ngoài im mà bấm chuột lại có tiếng.",
            "Trong điệp khúc cần kick tách khỏi bass mà không muốn dùng Fruity Limiter, thử sidechain bằng gì?"
        ]
    }.items():
        cases.extend(Case(kind,q,"") for q in texts)
    dump(path,[[c.kind,c.prompt,evaluate(c,"scoped",kb.DEFAULT)[0]] for c in cases])


def export(folder: Path, old: list, new: list, *, seed:int|None=None,
           versions:tuple[str,str]=("13","14"),fmt:str=FORMAT) -> None:
    count=len(old)
    if count not in (36,54) or len(new)!=count or len({p for _,p,_ in old})!=count:
        raise ValueError("count")
    folder.mkdir()
    rng=secrets.SystemRandom() if seed is None else random.Random(seed)
    pairs=list(zip(old,new,strict=True))
    rng.shuffle(pairs)
    order=[0,1]*(count//2)
    rng.shuffle(order)
    rows=[]
    key={}
    for i,(a,b) in enumerate(pairs):
        if a[:2]!=b[:2] or a[0] not in GROUPS:
            raise ValueError("case mismatch")
        for j in range(2):
            method=j^order[i]
            kind,question,answer=(a,b)[method]
            if not answer.strip() or any(x in answer.lower() for x in ("v13","v14","pc-14","pc-13")):
                raise ValueError("empty or unblinded")
            code=f"{i+1:02}{'AB'[j]}"
            row=[code,GROUPS[kind],question,answer]+[""]*7
            rows.append(row)
            key[code]=dict(method=method,digest=fingerprint(row),group=kind)
    for slot in SLOTS:
        with (folder/(slot+".csv")).open("x",encoding="utf-8-sig",newline="") as f:
            writer=csv.writer(f)
            writer.writerow(HEADER)
            writer.writerows(rows)
    dump(folder.parent/(folder.name+".private.json"),dict(version=fmt,count=count,rows=key,versions=versions,seed=seed))
    dump(folder/"status.json",dict(version=fmt,status="NOT RUN",scenarios=count,ratings=0))


def grade(folder: Path, *, versions:tuple[str,str]=("13","14"),fmt:str=FORMAT) -> dict:
    if any(p.name not in {"status.json","review-1.csv","review-2.csv"} for p in folder.iterdir()):
        raise ValueError("unexpected file or private key")
    key=json.loads((folder.parent/(folder.name+".private.json")).read_bytes())
    if (key["version"]!=fmt or json.loads((folder/"status.json").read_bytes())["version"]!=fmt or
            tuple(key.get("versions",("13","14")))!=versions):
        raise ValueError("version")
    lookup=key["rows"]
    count=key["count"]
    if count not in (36,54):
        raise ValueError("count")
    if set(lookup)!={f"{i+1:02}{letter}" for i in range(count) for letter in "AB"}:
        raise ValueError("ids")
    a,b=[read(folder/(slot+".csv"),lookup,set(lookup)) for slot in SLOTS]
    disputes=[]
    critical=[]
    results={}
    for k in lookup:
        if max(a[k][1],b[k][1]):
            critical.append(k)
        if (a[k][1]!=b[k][1] or abs(sum(a[k][0])-sum(b[k][0]))>=3 or
            any(abs(x-y)==2 for x,y in zip(a[k][0],b[k][0],strict=True))):
            disputes.append(k)
    for m in range(2):
        scores={k:(sum(a[k][0])+sum(b[k][0]))/2 for k in lookup if lookup[k]["method"]==m}
        results[versions[m]]={"mean":mean(scores.values()),
            "groups":{g:mean(score for k,score in scores.items() if lookup[k]["group"]==g) for g in GROUPS}}
    status="BLOCKED" if critical or disputes else "PASS" if results[versions[1]]["mean"]>=8 else "FAIL"
    return dict(status=status,critical=critical,disputes=disputes,ratings=4*len(lookup),results=results)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["collect","export","grade"])
    p.add_argument("path",type=Path)
    args=p.parse_args()
    if os.getenv("GEMINI_API_KEY") or not os.getenv("DAW_RUN"):
        raise SystemExit("offline only")
    if args.action=="collect":
        collect(args.path)
    elif args.action=="export":
        export(args.path,*[json.loads((args.path.parent/(str(n)+".json")).read_bytes()) for n in (13,14)])
    else:
        print(json.dumps(grade(args.path)))
