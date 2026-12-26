"""Measure learner-defined sections locally with bounded memory."""
from dataclasses import dataclass
from io import BytesIO
from itertools import pairwise
from math import log10
from typing import Literal

import numpy as np
import soundfile as sf

from .audio import MAX_SOURCE_SECONDS, inspect_audio
from .music_readings import Finding

SectionName=Literal["Intro","Verse","Pre-Chorus","Chorus","Hook","Bridge","Outro","Interlude","Drop","Break","Khác"]


@dataclass(frozen=True)
class SectionLevel:
    name: SectionName
    start: float
    end: float
    db: float | None
    delta: float | None
    levels: list[float | None]


def _level(power:float) -> float | None:
    return 10*log10(power) if power>0 else None


def arrangement_map(raw:bytes,markers:list[tuple[SectionName,float]]) -> tuple[list[SectionLevel],list[float|None],list[Finding]]:
    info=inspect_audio(raw)
    if info.container not in {"WAV","WAVEX"} or info.seconds>MAX_SOURCE_SECONDS:
        raise ValueError("Dùng WAV không quá 5 phút.")
    rate=info.rate
    frames=[round(t*rate) for _,t in markers]+[info.frames]
    if (not 2<=len(markers)<=32 or markers[0][1]!=0 or
            any(2*(b-a)<rate for a,b in pairwise(frames))):
        raise ValueError("Đặt mốc đầu ở 0, mỗi phần ít nhất nửa giây và theo đúng thứ tự.")
    sections:list[SectionLevel]=[]
    curve:list[float|None]=[]
    previous:float|None=None
    energy=0.
    bucket=0
    slice_start=0
    try:
        with sf.SoundFile(BytesIO(raw)) as wave:
            for i,(name,_) in enumerate(markers):
                first,last=frames[i:i+2]
                levels:list[float|None]=[]
                cursor=first
                total=0.
                while cursor<last:
                    # Split on either boundary. A marker need not be on the half-second grid.
                    boundary=min(round((bucket+1)*rate/2),info.frames)
                    stop=min(last,boundary)
                    data=wave.read(stop-cursor,dtype="float64",always_2d=True)
                    if len(data)!=stop-cursor or not np.isfinite(data).all() or np.max(np.abs(data))>np.finfo(np.float32).max.item():
                        raise ValueError("Mẫu âm thanh không hợp lệ.")
                    value=float(np.sum(data*data))/info.channels
                    # Retain exactly the intersection of this section and the 500 ms bin.
                    part=_level(value/(stop-cursor))
                    levels.append(None if part is None else round(part,2))
                    total+=value
                    energy+=value
                    cursor=stop
                    if stop==boundary:
                        level=_level(energy/(stop-slice_start))
                        curve.append(None if level is None else round(level,2))
                        slice_start=stop
                        energy=0.
                        bucket+=1
                db=_level(total/(last-first))
                delta=None if previous is None or db is None else round(db-previous,2)
                sections.append(SectionLevel(name,first/rate,last/rate,None if db is None else round(db,2),delta,levels))
                previous=db
    except RuntimeError as exc:
        raise ValueError("Không giải mã được WAV.") from exc
    findings:list[Finding]=[]
    jumps=[(i,s.delta) for i,s in enumerate(sections) if s.delta is not None]
    if jumps:
        i,change=max(jumps,key=lambda pair:abs(pair[1]))
        section=sections[i]
        findings.append(Finding("Chuyển đoạn cần nghe lại",
            f"Chênh RMS lớn nhất giữa hai phần đo được · {sections[i-1].name} → {section.name} tại {section.start:.3f} s ({change:+.2f} dB).",
            "So trung bình cả hai phần liền nhau có tín hiệu. Đây không phải mức nhảy tức thời tại mốc.",
            "Nghe qua mốc, rồi cân mức hai phần trong Playlist. Thử bỏ một lớp và nghe xem chỗ chuyển còn rõ không."))
    return sections,curve,findings
