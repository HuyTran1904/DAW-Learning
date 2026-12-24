"""Check the existing nine exercises against an independent event/PCM reader."""
from io import BytesIO
import mido
import numpy as np
import pytest
import soundfile as sf
from coach.style66 import pair,encode,validate_pair,weighted


@pytest.mark.parametrize("style",["R&B","Trap","Modern Pop"])
@pytest.mark.parametrize("lesson",[1,2,3])
@pytest.mark.parametrize("root,major,tempo,requested",[
    ("F#",True,175,2),("Bb",False,62,3),("D",False,120,4),("Eb",True,165,8),("G",True,40,32)])
def test_regions(style:str,lesson:int,root:str,major:bool,tempo:int,requested:int)->None:
    bars=min(requested,16,tempo*32//240)
    a,b=pair(style,lesson,root,major,tempo,bars,False)
    assert validate_pair(a,b,style,lesson)
    signals=[]
    for s,blob in zip((a,b),encode(a,b),strict=True):
        data=mido.MidiFile(file=BytesIO(s.midi()))
        assert data.ticks_per_beat==480
        tick=0
        live={}
        events=[]
        for m in mido.merge_tracks(data.tracks):
            tick+=m.time
            if m.type=="note_on" and m.velocity:
                assert (m.channel,m.note) not in live
                live[m.channel,m.note]=(tick,m.velocity)
            elif m.type in ("note_off","note_on"):
                start,v=live.pop((m.channel,m.note))
                events.append((start,tick-start,m.channel,m.note,v))
        assert not live and tick==1920*bars
        assert sorted(events)==sorted((n.tick,n.length,n.channel,n.pitch,n.velocity) for n in s.notes)
        x,rate=sf.read(BytesIO(blob))
        assert len(x)==round(data.length*rate) and rate==16000
        assert np.isfinite(x).all() and .001<np.max(abs(x))<.91
        signals.append(x)
    x,y=signals
    assert abs(20*np.log10(weighted(x)/weighted(y)))<.05
    changed=set(a.notes)^set(b.notes)
    if style=="Modern Pop" or (style=="R&B" and lesson==2) or (style=="Trap" and lesson!=2):
        assert {n.tick//1920 for n in changed}=={min(3,bars-1)}
    mask=np.ones(len(x),dtype=bool)
    scale=data.length*rate/(bars*1920)  # avoid propagating the final fractional sample
    for n in changed:
        mask[round(n.tick*scale):round((n.tick+n.length)*scale)]=False
    assert np.max(abs(x-y))>.001
    # The only permitted change away from altered notes is a constant level match.
    i=np.argmax(abs(x)*mask)
    if abs(x[i])>.001:
        assert np.max(abs(y[mask]-x[mask]*y[i]/x[i]))<2e-6


def test_color_explanation()->None:
    from coach.style66 import listening
    a,b=pair("R&B",2,"D",False,88,4,False)
    question,reason=listening(a,b,"R&B",2)
    assert "ô 4" in question and "C7" not in question
    assert "C7" in reason and "B♭" in reason and "58" in reason
