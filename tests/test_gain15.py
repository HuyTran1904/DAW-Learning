"""Generated calibration signals, including controls that must not count as gain."""
from io import BytesIO

import numpy as np
import pytest
import soundfile as sf

from coach.inspection14 import compare, revision


def wav(x: np.ndarray, rate: int, fmt: str) -> bytes:
    stream=BytesIO()
    sf.write(stream,x,rate,format="WAV",subtype=fmt)
    return stream.getvalue()


@pytest.mark.parametrize("rate",[44100,48000])
@pytest.mark.parametrize("channels",[1,2])
@pytest.mark.parametrize("fmt",["PCM_16","PCM_24","FLOAT"])
def test_reverse(rate:int, channels:int, fmt:str) -> None:
    t=np.arange(rate)/rate
    x=np.column_stack([.3*np.sin(2*np.pi*f*t) for f in (321,786)[:channels]])
    a,b=(wav(v,rate,fmt) for v in (x,x*.5))
    for left,right,sign in [(a,b,-1),(b,a,1)]:
        p=compare(left,right,revision(left),True)
        assert p["same_shape"] and not p["uncertain"]
        assert p["delta"]==pytest.approx(sign*6.020599913,abs=.001)
        assert max(p["trim"])==0 and sum(p["trim"])==pytest.approx(-6.020599913,abs=.001)


@pytest.mark.parametrize("case",["eq","compression","sample","pulse","clip","invert","quiet","halves","dither","floor"])
def test_boundaries(case:str) -> None:
    rate=44100
    t=np.arange(rate)/rate
    x=.25*np.sin(2*np.pi*333*t)+.08*np.sin(2*np.pi*3000*t)
    rng=np.random.default_rng(15)
    if case=="floor":
        x*=.001
    y=x*.5
    if case=="eq": y+=.01*np.sin(2*np.pi*3000*t)
    if case=="compression": y=np.tanh(4*x)/4
    if case=="sample": y=np.roll(y,1)
    if case=="pulse": y[100]+=.004
    if case=="clip": y=np.clip(y,-.14,.14)
    if case=="invert": y=-y
    if case=="quiet": y*=0
    if case=="halves": y[:rate//2]*=1.2
    if case=="dither": y+=(rng.random(rate)-rng.random(rate))/32768
    a,b=(wav(v,rate,"PCM_16") for v in (x,y))
    if case in {"sample","invert","quiet"}:
        with pytest.raises(ValueError):
            compare(a,b,revision(a),True)
        return
    p=compare(a,b,revision(a),True)
    assert p["same_shape"]==(case=="dither")
    assert p["uncertain"]==(case=="floor")
