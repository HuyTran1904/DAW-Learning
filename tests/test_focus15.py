"""Calibration oracle. Same section and onset, no commercial files."""
from io import BytesIO
import numpy as np
import mido
import pytest
import soundfile as sf
from api.inspect14 import inspect
from coach.inspection14 import revision
from coach.focus15 import focus


def render(x:np.ndarray) -> bytes:
    b=BytesIO()
    sf.write(b,x,48000,subtype="PCM_16",format="WAV")
    return b.getvalue()


def midi(delta:int,second:int,ppq:int=480) -> bytes:
    f=mido.MidiFile(type=0,ticks_per_beat=ppq)
    tr=f.add_track()
    for n in (delta,1920+second-delta-64):
        tr.append(mido.Message("note_on",note=42,time=n))
        tr.append(mido.Message("note_off",note=42,time=64))
    b=BytesIO()
    f.save(file=b)
    return b.getvalue()


@pytest.mark.parametrize("style",["R&B","Trap","Pop","Mix"])
@pytest.mark.parametrize("case",["empty","mapping","intentional","opposite","level","clip","mono","stem","pulse","soft","hook","silence"])
def test_focus(style:str,case:str) -> None:
    if case=="empty":
        assert "?" in focus({},style,"unknown","auto")["action"]
        return
    if case in ("opposite","mapping","intentional","hook"):
        a,b=midi(30,6),midi(12,24)
        data=inspect(a+(b if case=="opposite" else b""),len(a),"mid",revision(a),True,
                     None,None,None,2 if case=="hook" else None)
        result=focus(data,style,"unknown","groove" if case=="intentional" else "auto")
        if case=="opposite":
            assert "30 → 12" in result["measured"] and "6 → 24" in result["measured"]
            assert "xa lưới hơn" in result["measured"] and "gần lưới hơn" in result["measured"]
        if case=="intentional":
            assert "chủ ý" in result["limit"]
        if case=="mapping":
            assert "kick" in result["limit"]
        if case=="hook":
            assert "2" in result["measured"]
    else:
        t=np.arange(48000)/48000
        x=.32*np.sin(2*np.pi*500*t)
        if case=="clip": x*=5
        if case=="soft": x*=.001
        if case=="mono": x=np.column_stack((x,-x))
        if case=="pulse": x[30000]=.92
        if case=="silence": x[:12000]=0
        a=render(x)
        b=render(x*.5) if case=="level" else b""
        data=inspect(a+b,len(a),"wav",revision(a),True,None,None,None,None)
        result=focus(data,style,"stem" if case=="stem" else "mix","auto")
        if case=="level":
            assert "6.02" in result["measured"] and "mức" in result["limit"]
        if case=="clip": assert "trần" in result["measured"]
        if case=="pulse": assert abs(result["at"]-.625)<.00001
        if case=="silence": assert "0.25" in result["measured"]
        if case=="mono": assert "mono" in result["measured"]
        if case=="stem": assert "stem" in result["limit"]
        assert result["action"]!=focus(data,style,"mix","timing")["action"]
    assert result["action"] and result["check"] and result["limit"] and result["measured"]


def test_invalid_pair() -> None:
    a=midi(30,6)
    for b,expected in [(midi(10,20,ppq=96),revision(a)),(a,revision(a)),(midi(10,20),"stale")]:
        with pytest.raises(ValueError):
            inspect(a+b,len(a),"mid",expected,True,None,None,None,None)
