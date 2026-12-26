from io import BytesIO
from pathlib import Path
import mido
import numpy as np
import pytest
from scipy.io import wavfile
from coach.clap68 import offsets,technical,change
from api.clap68 import Book,Take,ledger,respond
from fastapi import HTTPException


def song(delay:int,tempo:int=500000)->bytes:
    smf=mido.MidiFile(type=1,ticks_per_beat=480)
    conductor=smf.add_track()
    conductor.extend([mido.MetaMessage("set_tempo",tempo=500000),
        mido.MetaMessage("time_signature",numerator=4,denominator=4),
        mido.MetaMessage("set_tempo",tempo=tempo,time=480)])
    track=smf.add_track()
    track.append(mido.Message("control_change",channel=9,control=64,value=127))
    t=0
    for i in range(16):
        tick=480+i*960+(delay if i==4 else 0)
        track.append(mido.Message("note_on",note=39,channel=9,time=tick-t))
        track.append(mido.Message("note_on",note=39,channel=9,velocity=0,time=60))
        t=tick+60
    track.append(mido.MetaMessage("end_of_track",time=15360-t))
    buf=BytesIO()
    smf.save(file=buf)
    return buf.getvalue()


def test_clap_measure_and_avoid_whole_song_claim()->None:
    a,b=offsets(song(48)),offsets(song(12))
    assert a[4]==50 and b[4]==12.5 and sum(a)==50
    assert change(a,b,0)==(4,37.5)
    assert change(a,b,50)[1]==0
    assert change(b,a,0)[1]==-37.5
    for bad in [b"bad",song(12,510000),song(260),bytes(512*1024+1)]:
        with pytest.raises(ValueError):
            offsets(bad)


def test_resume_consent_and_delete(tmp_path:Path)->None:
    db=tmp_path/"isolated"
    book=Book(profile="Blue",project="One",style="rnb")
    a=Take(delta=offsets(song(48)))
    b=Take(delta=offsets(song(12)))
    assert ledger(db,book).a is None
    write=book.model_copy(update={"op":"save","a":a,"consent":True})
    row=ledger(db,write)
    assert row.a==a and ledger(db,book)==row
    with pytest.raises(HTTPException):
        ledger(db,write.model_copy(update={"a":b}))
    with pytest.raises(HTTPException):
        ledger(db,write.model_copy(update={"consent":False,"revision":row.revision}))
    for k,v in [("profile","red"),("project","two"),("style","trap"),("target",50)]:
        assert not ledger(db,book.model_copy(update={k:v})).a
    reply=respond(a,b,0)
    assert "37.5" in reply.feedback and "ô 3" in reply.feedback and len(reply.clips)==2
    assert "giữ" in respond(a,a,0).feedback.lower()
    assert "xa hơn" in respond(b,a,0).feedback.lower()
    ledger(db,book.model_copy(update={"op":"forget","revision":row.revision}))
    assert not ledger(db,book).a
    with pytest.raises(HTTPException):
        ledger(db,write.model_copy(update={"revision":row.revision}))


@pytest.mark.parametrize("channels",[1,2])
def test_wave_measurements(channels:int)->None:
    # First sample >= 1 percent of peak. No timing inference from noisy audio.
    def technical_report(x:np.ndarray):
        stream=BytesIO()
        wavfile.write(stream,16000,np.tile(x[:,None],(1,channels)).astype("float32"))
        return technical(stream.getvalue())
    x=np.zeros(32000)
    assert "im lặng" in technical_report(x)
    x[3200:6400]=1
    assert "0.2000" in technical_report(x)
    assert str(channels*3200) in technical_report(x)
    assert "0.2000" in technical_report(.5*x)
    assert "clap" in technical_report(np.random.default_rng(4).normal(size=len(x))*.01)
