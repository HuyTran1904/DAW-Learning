"""Bounded PC review tools. No song names, audio or learner state persisted."""
from dataclasses import dataclass
from io import BytesIO
from itertools import groupby
from bisect import bisect_right
from math import log10

import mido
import numpy as np

from .audio import analyze
from .midi_reference import performance_map, KeyEvent, PedalEvent


@dataclass(frozen=True)
class Hit:
    bar: int
    beat: float
    time: float
    goal: float
    delta: float
    velocity: int
    duration: float
    lane: int


class MeterConflict(ValueError):
    """One grid cannot describe two metres, even on separate tracks."""


def grid(raw: bytes, lane: int, division: int, swing: float, delay: float, origin: float=0.) -> list[Hit]:
    """Compare each played note to its nearest grid point. Never invent missing notes."""
    if division not in (1,2,4) or swing and (division==1 or not .5<=swing<=.75):
        raise ValueError("Swing cần lưới chia hai hoặc bốn.")
    voices,_=performance_map(raw)
    song=mido.MidiFile(file=BytesIO(raw))
    ppq=song.ticks_per_beat
    if sum(map(len,song.tracks))>20000:
        raise ValueError("Tối đa 20.000 sự kiện.")
    ticks=[0]
    times=[0.]
    tempos=[500000]
    signatures: dict[int, tuple[int,int]] = {}
    t=0
    for m in mido.merge_tracks(song.tracks):
        t+=m.time
        if m.type=="time_signature":
            signature = (m.numerator, m.denominator)
            if m.numerator < 1 or signatures.setdefault(t, signature) != signature:
                raise MeterConflict("Chia tệp theo vùng cùng số chỉ nhịp. Kiểm tra các track cùng tick.")
        if m.type=="set_tempo":
            times.append(times[-1]+(t-ticks[-1])*tempos[-1]/(1e6*ppq))
            ticks.append(t)
            tempos.append(m.tempo)
    # SMF defaults to 4/4 until the first explicit event, not throughout the file.
    num, den = signatures.setdefault(0, (4,4))
    if any(sig != (num, den) for sig in signatures.values()):
        raise MeterConflict("Chia tệp theo vùng cùng số chỉ nhịp.")
    def to_time(tick: float) -> float:
        i=max(0,bisect_right(ticks,tick)-1)
        return times[i]+(tick-ticks[i])*tempos[i]/(1e6*ppq)
    def to_tick(sec: float) -> float:
        i=max(0,bisect_right(times,sec)-1)
        return ticks[i]+(sec-times[i])*1e6*ppq/tempos[i]
    rows=[]
    base=to_tick(origin)
    unit=ppq*4/den
    for events in voices.values():
        active=None
        # Release the preceding note before a retrigger at the same tick.
        for event in sorted(events,key=lambda e:(e.seconds,isinstance(e,KeyEvent) and e.pressed)):
            if not isinstance(event,KeyEvent) or event.midi!=lane:
                continue
            if event.pressed:
                if active:
                    raise ValueError("Trùng nốt chưa nhả trên cùng kênh.")
                active=event
            elif active:
                sec=active.seconds
                index=round((to_tick(sec-delay/1000)-base)*division/unit)
                def point(k: int) -> float:
                    shifted=k+(2*swing-1 if swing and k%2 else 0)
                    return to_time(base+shifted*unit/division)+delay/1000
                k=min(range(index-2,index+3),key=lambda i:abs(point(i)-sec))
                goal=point(k)
                if sec>900 or len(rows)>=4096 or event.seconds<=sec:
                    raise ValueError("Kiểm tra độ dài MIDI hoặc tách đoạn ngắn hơn.")
                rows.append(Hit(k//(num*division)+1,1+(k/division)%num,sec,goal,(sec-goal)*1000,
                                active.velocity,event.seconds-sec,lane))
                active=None
        if active:
            raise ValueError("Thiếu điểm nhả nốt.")
    if not rows:
        raise ValueError("Không có nốt trên lane này. Kiểm tra số MIDI.")
    return sorted(rows,key=lambda r:r.time)


def voicings(raw: bytes) -> list[tuple[float,tuple[int,...]]]:
    """Return active pitches after each attack including CC64 tails."""
    voices,_=performance_map(raw)
    timeline=sorted(((e.seconds,i,e) for i,events in enumerate(voices.values()) for e in events),
                    key=lambda x:x[0])
    if len(timeline)>20000:
        raise ValueError("Quá nhiều sự kiện.")
    held=set()
    sustained=set()
    pedal=set()
    attacks=[]
    for sec,group in groupby(timeline,key=lambda row:row[0]):
        events=list(group)
        # Resolve controller state for this tick, then releases, then attacks.
        # Voice identity includes track and channel, even for unisons.
        for _,i,e in events:
            if isinstance(e,PedalEvent):
                if e.value>=64:
                    pedal.add(i)
                else:
                    pedal.discard(i)
                    sustained={n for n in sustained if n[0]!=i}
        for _,i,e in events:
            if isinstance(e,KeyEvent) and not e.pressed:
                key=i,e.midi
                if key in held and i in pedal:
                    sustained.add(key)
                held.discard(key)
        starts={(i,e.midi) for _,i,e in events if isinstance(e,KeyEvent) and e.pressed}
        if starts:
            held.update(starts)
            sustained.difference_update(starts)
            if len(held)+len(sustained)>128 or len(attacks)>=4096:
                raise ValueError("Tách riêng bè cần nghe.")
            attacks.append((sec,tuple(sorted(n for _,n in held|sustained))))
    return attacks


def compatible(x: np.ndarray,y: np.ndarray) -> bool:
    """Conservative same-rate zero-lag screen. Cannot prove song identity."""
    if x.shape!=y.shape or len(x)<16:
        return False
    checked=0
    for a,b in zip(np.array_split(x,4),np.array_split(y,4),strict=True):
        a=a[::max(1,len(a)//16000)]
        b=b[::max(1,len(b)//16000)]
        power=np.sqrt(np.mean(a*a,axis=0)*np.mean(b*b,axis=0))
        if max(power)<1e-8:
            if max(np.mean(a*a),np.mean(b*b))>1e-6:
                return False
            continue
        if max(abs(np.mean(a*b,axis=0))/np.maximum(power,1e-12))<.7:
            return False
        checked+=1
    return checked>0


def contrast(raw: bytes, verse: float, hook: float, duration: float) -> dict[str,float]:
    if abs(verse-hook)<duration:
        raise ValueError("Chọn hai đoạn không chồng lấn.")
    a,b=[analyze(raw,start=t,duration=duration) for t in (verse,hook)]
    if min(a.rms,b.rms)<1e-4:
        raise ValueError("Một đoạn quá nhỏ để so phổ.")
    keys=[k for k in a.bands if a.bands[k] is not None and b.bands[k] is not None]
    if not keys:
        raise ValueError("Thiếu dải tần chung.")
    return {"delta_db":20*log10(b.rms/a.rms),
            "spectrum_change":sum(abs(a.bands[k]-b.bands[k]) for k in keys)/2}


def timing_trend(hits: list[Hit]) -> str:
    """Slope of grid error in ms per second, not a tempo estimate."""
    if len(hits)<4 or len({h.bar for h in hits})<2:
        return ""
    t=np.asarray([h.goal for h in hits])
    t=t-t.mean()
    if np.ptp(t)<1:
        return ""
    delta=np.asarray([h.delta for h in hits])
    slope=float(t@delta/(t@t))
    velocity=[h.velocity for h in hits]
    return (f" Xu hướng lệch {slope:+.2f} ms/s so với lưới · lực MIDI "
            f"{min(velocity)}–{max(velocity)}. So click ở đầu và cuối. "
            "Đổi cách nhấn hoặc ghép nhầm phách cũng có thể tạo xu hướng này.")


PITCHES="C C# D D# E F F# G G# A A# B".split()
CHORDS={(0,4,7):"", (0,3,7):"m", (0,3,6):"dim", (0,4,7,10):"7",
        (0,4,7,11):"maj7", (0,3,7,10):"m7", (0,3,6,10):"m7b5",
        (0,2,4,7,10):"9", (0,2,4,7,11):"maj9", (0,2,3,7,10):"m9",
        (0,2,3,5,7,10):"m11", (0,2,4,5,7,9,10):"13",
        (0,4,7,9):"6", (0,3,7,9):"m6"}


def chord_choices(notes: tuple[int,...]) -> list[str]:
    """Exact pitch-class matches. No implied roots, key or harmonic function."""
    if not notes:
        return []
    bass=min(notes)%12
    classes={n%12 for n in notes}
    labels=[]
    for root in sorted(classes,key=lambda n:(n!=bass,n)):
        quality=CHORDS.get(tuple(sorted((n-root)%12 for n in classes)))
        if quality is not None:
            labels.append(PITCHES[root]+quality+("/"+PITCHES[bass] if root!=bass else ""))
    return labels
