"""Answers in ticks calculated independently. Tolerance one tick at 120 BPM."""
from io import BytesIO

import mido
import numpy as np
import pytest
import soundfile as sf

from coach.studio_review import grid, compatible, contrast


def midi(ticks,changes=(),lane=36):
    song=mido.MidiFile(ticks_per_beat=480)
    track=song.add_track()
    events=[(t,mido.MetaMessage("set_tempo",tempo=b)) for t,b in changes]
    for t in ticks:
        events.extend([(t,mido.Message("note_on",note=lane,velocity=83)),(t+12,mido.Message("note_off",note=lane))])
    prev=0
    for t,msg in sorted(events,key=lambda e:e[0]):
        track.append(msg.copy(time=t-prev))
        prev=t
    out=BytesIO()
    song.save(file=out)
    return out.getvalue()


@pytest.mark.parametrize("tick,expected",[(0,0),(24,25),(29,30),(-19,-20),(-1,-1),(1,1),(48,50),(-48,-50)])
def test_grid(tick,expected):
    rows=grid(midi([480+tick,2400+tick]),36,1,0,0)
    assert len(rows)==2 and rows[1].bar==2
    assert all(abs(r.delta-expected)<=1.05 for r in rows)


def test_map():
    assert grid(midi([504],[(480,1000000)]),36,1,0,0)[0].delta==pytest.approx(50)
    assert grid(midi([288]),36,2,.6,0)[0].delta==pytest.approx(0)
    assert grid(midi([504]),36,1,0,25)[0].delta==pytest.approx(0)
    with pytest.raises(ValueError):
        grid(midi([0],lane=42),36,1,0,0)


def render(x,rate=16000):
    b=BytesIO()
    sf.write(b,x,rate,format="WAV",subtype="FLOAT")
    return b.getvalue()


@pytest.mark.parametrize("mode",["same","gain","delay","drift","unrelated","silence","tail","polarity"])
def test_pairs(mode):
    x=np.random.default_rng(137).normal(0,.1,64000)
    y={"same":x,"gain":x*.4,"delay":np.roll(x,480),"drift":np.interp(np.arange(len(x))*1.01,np.arange(len(x)),x),
       "unrelated":np.random.default_rng(138).normal(0,.1,len(x)),"silence":x*0,"tail":x[:-480],"polarity":-x}[mode]
    assert compatible(x[:,None],y[:,None])==(mode in {"same","gain","polarity"})


@pytest.mark.parametrize("factor",[.25,.5,1,1.25,1.5,2,3,4])
def test_arrangement(factor):
    x=.03*np.sin(np.arange(16000)*np.pi/16)
    r=contrast(render(np.r_[x,x*factor]),0,1,1)
    assert r["delta_db"]==pytest.approx(20*np.log10(factor),abs=.001)
    assert r["spectrum_change"]<.001


@pytest.mark.parametrize("pitches",[(64,67,72),(60,64,67,71),(60,64,67,70,74),(64,67,71,74),(60,62),(40,55,64,76),(69,),(48,60,72)])
def test_harmony(pitches):
    from coach.studio_review import voicings
    song=mido.MidiFile(ticks_per_beat=480)
    track=song.add_track()
    track.append(mido.Message("control_change",control=64,value=127))
    for pitch in pitches:
        track.append(mido.Message("note_on",note=pitch,velocity=75,time=10))
        track.append(mido.Message("note_off",note=pitch,time=10))
    track.append(mido.Message("control_change",control=64,value=0))
    track.append(mido.Message("note_on",note=62,velocity=75,time=480))
    out=BytesIO()
    song.save(file=out)
    assert [notes for _,notes in voicings(out.getvalue())][-2:]==[pitches,(62,)]


@pytest.mark.parametrize("kind",["lowend","vocal","arrangement"])
@pytest.mark.parametrize("genre",["","R&B","Trap","Pop"])
def test_clips(kind,genre):
    pytest.importorskip("fastapi")
    from api.review import Submission,review
    from base64 import b64decode
    raw=render(.1*np.sin(np.arange(32000)*np.pi/100))
    q=Submission(kind=kind,genre=genre,hook=1,length=1,aligned=True)
    result=review(q,raw,raw if kind!="arrangement" else b"")
    assert result.evidence and result.listen and result.limitation
    a,b=result.window
    waves=[sf.read(BytesIO(b64decode(c.wav)))[0] for c in result.clips]
    assert len(waves[0])==round((b-a)*16000)
    if kind!="arrangement":
        np.testing.assert_allclose(waves[2],waves[0]+waves[1],atol=1e-6)


def test_reference_assignment():
    pytest.importorskip("fastapi")
    from api.review import review,Submission
    r=review(Submission(kind="reference",aligned=True),midi([24,48,960]),midi([0,480,960]))
    assert [h.delta for h in r.hits]==[25,0]
    assert "1 th" in r.evidence and len(r.chords)==2


@pytest.mark.parametrize("cents",[-100,-50,0,30,80,110])
def test_reference_pitch(cents):
    pytest.importorskip("fastapi")
    from api.review import review,Submission
    song=mido.MidiFile(ticks_per_beat=480)
    track=song.add_track()
    track.append(mido.Message("note_on",note=69,velocity=80))
    track.append(mido.Message("note_off",note=69,time=960))
    ref=BytesIO()
    song.save(file=ref)
    tone=.15*np.sin(2*np.pi*440*(2**(cents/1200))*np.arange(16000)/16000)
    r=review(Submission(kind="melody",aligned=True),render(tone),ref.getvalue())
    assert r.tuning[0]==pytest.approx(cents,abs=3)
    assert r.clips
    assert review(Submission(kind="melody",aligned=True),render(tone*0),ref.getvalue()).tuning==[None]
