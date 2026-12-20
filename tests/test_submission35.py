"""Analytical controls. 480 ticks/quarter at 120 BPM gives exactly 960 ticks/s.
No production DSP is used for targets or rendering. These are not performances.
"""
from io import BytesIO

import mido
import numpy as np
import pytest
import soundfile as sf

pytest.importorskip("fastapi")
from api.review import Submission, review


def midi(events: list[tuple[int,int]], pitch: int=36, length: int=30) -> bytes:
    f=mido.MidiFile(type=0,ticks_per_beat=480)
    track=f.add_track()
    clock=0
    for tick,velocity in sorted(events):
        track.append(mido.Message("note_on",note=pitch,velocity=velocity,time=tick-clock))
        track.append(mido.Message("note_off",note=pitch,time=length))
        clock=tick+length
    buf=BytesIO()
    f.save(file=buf)
    return buf.getvalue()


def wave(samples: np.ndarray, rate: int=16000) -> bytes:
    f=BytesIO()
    sf.write(f,samples,rate,format="WAV",subtype="FLOAT")
    return f.getvalue()


# Each submission has a missing target, timing offset, and a changed accent.
# Alternate takes add an unmatched strike and a progressive drift.
@pytest.mark.parametrize("missing",range(1,7))
@pytest.mark.parametrize("offset,drift,accent,extra",[
    (-36,0,-25,False),(48,0,20,True),(-22,5,15,True),(32,-7,-12,False),(5,9,-31,True)])
def test_composite_submissions(missing: int,offset: int,drift: int,accent: int,extra: bool) -> None:
    target=[(480*(i+1),80) for i in range(8)]
    errors=[offset+i*drift for i in range(8) if i!=missing]
    take=[(t+offset+i*drift,80+(accent if i==0 else 0)) for i,(t,_) in enumerate(target) if i!=missing]
    if extra:
        take.append((960*5,70))
    r=review(Submission(kind="reference",aligned=True),midi(take),midi(target))
    assert len(r.hits)==7 and "1 thiếu" in r.evidence and f"{int(extra)} thừa" in r.evidence
    assert [h.delta for h in r.hits]==pytest.approx([v*1000/960 for v in errors],abs=.01)
    assert r.hits[0].velocity==80+accent
    assert f"{accent:+d}" in r.evidence and "velocity" in r.evidence


@pytest.mark.parametrize("pitch",[57,64,69])
@pytest.mark.parametrize("detune",[-41,-13,19,38])
def test_vocal_control(pitch: int,detune: int) -> None:
    frequency=440*2**((pitch-69+detune/100)/12)
    signal=np.sin(np.arange(16000)*2*np.pi*frequency/16000)*.12
    r=review(Submission(kind="melody",aligned=True),wave(signal),midi([(0,80)],pitch,960))
    assert r.tuning[0]==pytest.approx(detune,abs=4)


@pytest.mark.parametrize("ratio",[.25,.5,.9,1.,1.1,1.5,2.,3.])
def test_section_gain(ratio: float) -> None:
    x=.1*np.sin(2*np.pi*220*np.arange(16000)/16000)
    r=review(Submission(kind="arrangement",length=1,hook=1),wave(np.r_[x,x*ratio]))
    assert f"{20*np.log10(ratio):+.2f} dB" in r.evidence


@pytest.mark.parametrize("kind,freq", [("lowend",85),("vocal",800)])
@pytest.mark.parametrize("error",["length","rate","silence"])
def test_invalid_stems(kind: str,freq: int,error: str) -> None:
    x=.1*np.sin(2*np.pi*freq*np.arange(16000)/16000)
    second={"length":wave(x[:-100]),"rate":wave(x,22050),"silence":wave(0*x)}[error]
    with pytest.raises(ValueError,match="cùng thời lượng|quá nhỏ"):
        review(Submission(kind=kind,aligned=True,length=1),wave(x),second)


@pytest.mark.parametrize("offbeat_tick",[240,270,300,320])
def test_swing_is_target_not_error(offbeat_tick: int) -> None:
    pattern=[(480*i+step,90 if step==0 else 60) for i in range(8) for step in [0,offbeat_tick]]
    r=review(Submission(kind="groove",division=2,swing=offbeat_tick/480,genre="RNB"),midi(pattern))
    assert [h.delta for h in r.hits]==pytest.approx([0]*16,abs=.01)
    assert "chủ ý" in r.action
