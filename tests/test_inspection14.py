"""Closed-form DSP oracles fixed before implementation. No recorded music."""
from io import BytesIO
from math import sqrt,log10
import mido
import numpy as np
import pytest
import soundfile as sf
from coach.inspection14 import listen, timeline, compare, revision


def wave(samples,rate=48000):
    out=BytesIO()
    sf.write(out,samples,rate,format="WAV",subtype="FLOAT")
    return out.getvalue()


def tone(rate=48000,amp=.3):
    return amp*np.sin(2*np.pi*400*np.arange(rate)/rate)


@pytest.mark.parametrize("case",range(20))
def test_signal(case):
    rate=(44100,48000)[case%2]
    x=tone(rate)
    if case<8:
        value=.025*(case+1)
        y=tone(rate,value)
        if case>=4:
            y=np.column_stack([y,(-1 if case%2 else 1)*y])
        reading=listen(wave(y,rate),"wav")
        assert reading["peak"]==pytest.approx(abs(y).max(),abs=1e-7)
        assert reading["rms"]==pytest.approx(value/sqrt(2),abs=1e-7)
        assert reading["hz"]==pytest.approx(400,abs=4)
        if case>=4:
            assert reading["mono"]==pytest.approx(0 if case%2 else value/sqrt(2),abs=1e-7)
    elif case<10:
        reading=listen(wave(np.r_[np.zeros(rate//2),x],rate),"wav")
        assert reading["quiet"]==pytest.approx(.5,abs=1/rate)
    elif case<12:
        x[rate//2:rate//2+4]=-1
        reading=listen(wave(x,rate),"wav")
        assert reading["rail"]==4 and reading["at"]==pytest.approx(.5,abs=1/rate)
    elif case<14:
        x=np.random.default_rng(900+case).normal(0,.1,rate)
        assert listen(wave(x,rate),"wav")["rms"]==pytest.approx(sqrt(sum(v*v for v in x)/rate),abs=1e-7)
    elif case==14:
        x[rate//2:]*=.25
        assert listen(wave(x,rate),"wav")["spread"]==pytest.approx(20*log10(4),abs=.001)
    else:
        with pytest.raises(ValueError):
            if case==15:
                listen(wave(x*0,rate),"wav")
            if case==16:
                listen(b"RIFF-invalid","wav")
            if case==17:
                listen(wave(x,rate),"mid")
            if case==18:
                listen(wave(np.zeros(8000*301),8000),"wav")
            if case==19:
                listen(wave(np.zeros((rate,3)),rate),"wav")


def performance(ppq=480,vel=92,shift=0,pedal=False,beats=4):
    file=mido.MidiFile(type=1,ticks_per_beat=ppq)
    file.add_track().extend([mido.MetaMessage("time_signature",numerator=beats,denominator=4),
        mido.MetaMessage("set_tempo",tempo=500000),mido.MetaMessage("set_tempo",time=ppq,tempo=1000000)])
    track=file.add_track()
    if pedal:
        track.append(mido.Message("control_change",control=64,value=127))
    track.extend([mido.Message("note_on",note=62,time=ppq//2+shift,velocity=vel),
        mido.Message("note_on",note=62,velocity=0,time=ppq)])
    if pedal:
        track.append(mido.Message("control_change",control=64,value=0,time=ppq//2))
    track.extend([mido.Message("note_on",note=60,velocity=55,time=beats*ppq-ppq*3//2-(ppq//2 if pedal else 0)),
                  mido.Message("note_off",note=60,time=ppq)])
    out=BytesIO()
    file.save(file=out)
    return out.getvalue()


@pytest.mark.parametrize("case",range(20))
def test_map(case):
    if case>=16:
        with pytest.raises(ValueError):
            timeline([b"",b"MThd",b"RIFF",b"MThd"*140000][case-16])
        return
    ppq=(240,480,960,120)[case%4]
    shift=case//2
    vel=10+case
    beats=3+case%2
    report=timeline(performance(ppq,vel,shift,case>=8,beats))
    a,b=report["notes"]
    assert report["ppq"]==ppq and report["tempo"]==[[0,120],[ppq,60]]
    assert a["offset"]==shift and a["velocity"]==vel and a["ticks"]==ppq
    assert a["seconds"]==pytest.approx(.25+.5*shift/ppq,abs=1e-8)
    assert a["duration"]==pytest.approx(.75+.5*shift/ppq,abs=1e-8)
    assert a["sustain"]==pytest.approx(.5 if case>=8 else 0,abs=1e-8)
    assert b["bar"]==2 and b["beat"]==1
    assert b["seconds"]==pytest.approx(beats-.5+shift/ppq,abs=1e-8)


@pytest.mark.parametrize("case",range(20))
def test_pair(case):
    x=tone()
    a=wave(x)
    if case<12:
        ratio=(case+1)/16
        b=wave(x*ratio)
        if case%2:
            a,b=b,a
            ratio=1/ratio
        report=compare(a,b,revision(a),True)
        assert report["delta"]==pytest.approx(20*log10(ratio),abs=.0001)
        assert report["trim"][1]-report["trim"][0]==pytest.approx(-report["delta"],abs=.0001)
        assert report["revision"]==revision(b)
        assert report["same_shape"]
    elif case==12:
        b=wave(np.r_[x[:24000]*.75,x[24000:]*1.25])
        report=compare(a,b,revision(a),True)
        assert report["changes"][0]<0<report["changes"][1]
        assert not report["same_shape"]
    else:
        b={13:wave(x*0),14:wave(x[1:]),15:wave(np.roll(x,27)),16:b"bad",17:a,
           18:wave(x*.5),19:wave(x*.8)}[case]
        with pytest.raises(ValueError):
            compare(a,b,"stale" if case==18 else revision(a),case!=19)


def test_api_scope_roles(tmp_path):
    from fastapi.testclient import TestClient
    from api.main import create_app
    with TestClient(create_app(tmp_path/"empty.db"),base_url="http://127.0.0.1") as c:
        def post(body, **kw):
            return c.post("/api/v1/inspect14",params=kw,content=body,headers={"x-classroom":"1"})
        raw=performance()
        data=post(raw,size=len(raw),ext="mid",channel=2,bass=1,pitch=36,hook=2).json()
        assert data["midi"]["hook"]["bar"]==2 and data["midi"]["contacts"]==[]
        assert post(raw,size=len(raw),ext="mid",channel=2).status_code==422
        assert post(raw,size=len(raw),ext="wav").status_code==422
        x=tone()
        a,b=wave(x),wave(x*.5)
        row=post(a,size=len(a),ext="wav").json()
        assert row["source"]==revision(a) and len(row["clips"])==1
        assert post(a+b,size=len(a),ext="wav",expected="old",aligned=True).status_code==422
        assert post(a+wave(np.roll(x,1)),size=len(a),ext="wav",expected=revision(a),aligned=True).status_code==422
        assert post(a+b,size=len(a),ext="wav",expected=revision(a),aligned=True).json()["pair"]["delta"]<0


def test_roles_and_overlap():
    f=mido.MidiFile(type=0,ticks_per_beat=480)
    t=f.add_track()
    for channel,pitch,delay in [(0,60,0),(0,67,0),(9,36,30),(0,60,12)]:
        t.append(mido.Message("note_on",channel=channel,note=pitch,time=delay))
    for channel,pitch in [(0,60),(0,67),(9,36),(0,60)]:
        t.append(mido.Message("note_off",channel=channel,note=pitch,time=50))
    out=BytesIO()
    f.save(file=out)
    data=timeline(out.getvalue(),(10,36),1)
    assert data["contacts"]==[30] and data["overlaps"]==[42]
    assert data["voices"]==[[0,1,[60,67]]]
