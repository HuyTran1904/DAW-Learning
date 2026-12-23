"""Local pilot only. Never persist audio, attachments or free text in the ballot."""
from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from secrets import randbelow

import numpy as np
import soundfile as sf

from .pilot39 import COLUMNS, ROLES, read, summarize


def windows(pair: tuple[bytes,bytes],start: int,length: int) -> tuple[bytes,bytes]:
    """Same export origin, same device format, RMS attenuation only, no alignment guesses."""
    if not 0<=start or not 1<=length<=8:
        raise ValueError("choose one to eight seconds")
    regions=[]
    layout=None
    for raw in pair:
        with sf.SoundFile(BytesIO(raw)) as f:
            shape=f.samplerate,f.channels,f.frames
            if (f.format not in {"WAV","WAVEX"} or f.channels not in (1,2) or
                    not 8000<=f.samplerate<=96000 or layout and shape!=layout or
                    f.frames<(start+length)*f.samplerate):
                raise ValueError("export matching WAVs with the same start, end, rate and channels")
            layout=shape
            f.seek(start*f.samplerate)
            block=f.read(length*f.samplerate,always_2d=True)
            if len(block)!=length*f.samplerate or not np.isfinite(block).all():
                raise ValueError("incomplete or invalid audio")
            regions.append(block)
    rms=[float(np.sqrt(np.mean(x*x))) for x in regions]
    if min(rms)<1e-5:
        raise ValueError("no usable signal")
    target=min(.08,*rms,*(.85*r/np.max(np.abs(x)) for x,r in zip(regions,rms,strict=True)))
    clips=[]
    for block,level in zip(regions,rms,strict=True):
        stream=BytesIO()
        sf.write(stream,block*(target/level),layout[0],format="WAV",subtype="PCM_16")
        clips.append(stream.getvalue())
    if clips[0]==clips[1]:
        raise ValueError("same excerpt")
    return clips[0],clips[1]


def select(folder: Path,key: str) -> tuple[str,tuple[bytes,bytes]]:
    rows=[r for r in read(folder/"rights.csv",COLUMNS) if r["id"]==key]
    if (len(rows)!=1 or key not in {f"PC-{i:02}" for i in range(1,13)}
            or not all(v.strip() for v in rows[0].values())
            or not all(rows[0][k]=="yes" for k in ("active","consent","permission"))):
        raise ValueError("missing paired consent")
    row=rows[0]
    digest=sha256(json.dumps(row,sort_keys=True).encode())
    takes=[]
    for name in (row["file_a"],row["file_b"]):
        path=folder/name
        if (path.name!=name or path.is_symlink() or path.resolve().parent!=folder.resolve()
                or path.suffix.lower()!=".wav" or not path.is_file() or path.stat().st_size>64*2**20):
            raise ValueError("local WAV required, up to 64 MiB per take")
        raw=path.read_bytes()
        digest.update(sha256(raw).digest())
        takes.append(raw)
    if takes[0]==takes[1]:
        raise ValueError("identical WAVs")
    return digest.hexdigest(),(takes[0],takes[1])


def ask(command: Callable[[],str],play: Callable[[int],None]) -> int|None:
    heard=set()
    while True:
        value=command().strip().lower()
        if value=="q":
            return None
        if value in {"1","2"}:
            play(int(value))
            heard.add(value)
        elif value in {"x","y","?"} and len(heard)==2:
            return {"x":1,"y":2,"?":0}[value]


def votes(folder: Path,key: str,revision: str) -> list[dict]:
    responses=[]
    for role in ROLES:
        path=folder/f"{key}-{role}-{revision}.json"
        if not path.exists():
            continue
        if path.is_symlink() or path.stat().st_size>1024:
            raise ValueError("invalid ballot")
        vote=json.loads(path.read_bytes())
        if (vote["role"]!=role or vote["revision"]!=revision or
                type(vote["start"]) is not int or type(vote["length"]) is not int or
                vote["start"]<0 or not 1<=vote["length"]<=8 or
                vote["outcome"] not in {"before","after","unclear"}):
            raise ValueError("invalid vote")
        responses.append(vote)
    if len({(r["start"],r["length"]) for r in responses})>1:
        raise ValueError("different listening windows")
    return responses


def ballot(folder: Path,key: str,role: str,start: int,length: int) -> None:
    """A facilitator keeps the mapping private until all three listeners have voted."""
    if role not in ROLES:
        raise ValueError("unknown role")
    summarize(folder)
    revision,raw=select(folder,key)
    destination=folder/f"{key}-{role}-{revision}.json"
    if destination.exists():
        raise FileExistsError("already voted")
    def same_window() -> None:
        if any((v["start"],v["length"])!=(start,length) for v in votes(folder,key,revision)):
            raise ValueError("use the same excerpt for every role")
    same_window()
    clips=windows(raw,start,length)
    del raw
    def check() -> None:
        if select(folder,key)[0]!=revision:
            raise PermissionError("stop, review changed")
    import winsound
    swap=randbelow(2)
    def play(number: int) -> None:
        check()
        winsound.PlaySound(clips[(number-1)^swap],winsound.SND_MEMORY|winsound.SND_NODEFAULT)
    print(f"{key} · {start}–{start+length} giây · Giảm âm lượng trước khi nghe. Hai đoạn đã cân RMS.")
    print("Nghe cả hai rồi chọn bản gần mục tiêu hơn. Cân RMS không bảo đảm nghe to bằng nhau.")
    choice=ask(lambda:input("1 / 2 phát · x chọn 1 · y chọn 2 · ? chưa rõ · q hủy > "),play)
    if choice is None:
        return
    check()
    same_window()
    outcome="unclear" if choice==0 else ("before","after")[(choice-1)^swap]
    with destination.open("x",encoding="utf8") as f:
        json.dump(dict(revision=revision,role=role,start=start,length=length,outcome=outcome),f)
    print("Đã ghi lựa chọn riêng trên máy.")


def tally(folder: Path) -> dict:
    """Compare completed panels only. Re-check eligibility and exclude revoked/old ballots."""
    summarize(folder)
    paired=complete=0
    totals=Counter()
    for row in read(folder/"rights.csv",COLUMNS):
        key=row["id"]
        if not row["file_b"] or not all(row[k]=="yes" for k in ("active","permission","consent")):
            continue
        if any(Path(row[k]).suffix.lower()!=".wav" for k in ("file_a","file_b")):
            continue
        revision=select(folder,key)[0]
        paired+=1
        responses=votes(folder,key,revision)
        if len(responses)==len(ROLES):
            complete+=1
            totals.update(r["outcome"] for r in responses)
    return dict(status="REVIEW_REQUIRED" if complete else "NOT_RUN",paired=paired,
                complete=complete,pending=paired-complete,votes=dict(totals))
