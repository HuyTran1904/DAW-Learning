from base64 import b64decode
from collections import Counter
from io import BytesIO
from pathlib import Path
import mido
import numpy as np
import pytest
from scipy.io import wavfile
from fastapi import HTTPException

from api.labs37 import workshops, audition, export, STYLES
from coach import knowledge as kb
from coach.lab_audio import STUDIES, example


def test_progression(tmp_path: Path) -> None:
    labs=workshops(tmp_path)
    assert len(labs)==len({r.title for r in labs})==len({r.id for r in labs})==len({r.action for r in labs})==35
    assert Counter(r.style for r in labs)=={style:7 for style in STYLES.values()}
    for style in STYLES.values():
        route=[r for r in labs if r.style==style]
        assert len({x.pair for x in route})>=2
        assert [x.next_id for x in route]==[x.id for x in route[1:]]+[""]
        assert [x.prerequisite for x in route[1:]]==[x.title for x in route[:-1]]
        for item in route:
            assert item.url.startswith("https://")
            assert all(v for k,v in item.model_dump().items() if k!="next_id")


@pytest.mark.parametrize("pair",list(STUDIES))
def test_midi_audio(pair: str,tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(kb,"DEFAULT",tmp_path)
    key=next(w.id for w in workshops(tmp_path) if w.pair==pair)
    preview=audition(key)
    assert len(preview.clips)==2
    signals=[]
    for i,letter in enumerate("AB"):
        song=mido.MidiFile(file=BytesIO(export(key,letter).body))
        rate,x=wavfile.read(BytesIO(b64decode(preview.clips[i].wav)))
        assert rate==16000 and len(x)/rate==pytest.approx(song.length,abs=1/rate)
        assert preview.seconds==pytest.approx(song.length)
        assert song.ticks_per_beat==480
        t=0
        notes=[]
        for event in song.tracks[0]:
            t+=event.time
            if event.type=="note_on":
                notes.append((t,event.note,event.velocity))
                pos=round(t*len(x)/(1920*STUDIES[pair][2]))
                assert np.max(np.abs(x[pos:pos+256]))>.001
        assert notes==[(n.tick,n.pitch,n.velocity) for n in example(pair,bool(i)).notes]
        assert np.max(np.abs(x))<=.901
        signals.append(x)
    assert not np.array_equal(*signals)
    assert np.mean(signals[0]**2)==pytest.approx(np.mean(signals[1]**2),rel=1e-5)


def test_independent_musical_changes() -> None:
    def hits(pair: str, b: bool, channel: int) -> list:
        return [n for n in example(pair,b).notes if n.channel==channel]
    assert [n.tick for n in hits("pocket",True,0)]==[18,978,1938,2898]
    assert [n.tick for n in hits("answer",True,1)][:3]==[960,1200,1440]
    assert [n.pitch for n in hits("near",True,0)][8:12]==[57,60,64,67]
    assert hits("push",True,0)[3].tick==1680
    assert hits("hook",False,0)[-1].pitch==69 and hits("hook",True,0)[-1].pitch==71
    assert len(hits("lift",True,1))==6 and not hits("lift",False,1)
    assert hits("tail",True,0)[0].length<480<hits("tail",False,0)[0].length
    assert [n.tick for n in hits("roll",True,9) if 1440<=n.tick<1920]==[1440,1600,1760]
    assert hits("breath",True,0)[3].length==120
    assert [n.velocity for n in hits("swell",True,0)[::3]]==[42,62,83,106]


def test_revocation(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(kb,"DEFAULT",tmp_path)
    item=workshops(tmp_path)[1]
    kb.remove(item.source,tmp_path)
    assert all(w.source!=item.source and w.next_id!=item.id for w in workshops(tmp_path))
    with pytest.raises(HTTPException):
        audition(item.id)
    with pytest.raises(HTTPException):
        export(item.id,"A")
