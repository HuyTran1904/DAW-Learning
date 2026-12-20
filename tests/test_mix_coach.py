from base64 import b64decode
from io import BytesIO

import numpy as np
import pytest
import soundfile as sf
from api.mix_coach import Question, measure
from coach.audio import supports_mp3


def wav(kind: str="flip", rate: int=16000, level: float=.5) -> bytes:
    tone=np.round(32766*level*np.sin(np.arange(rate*8)*2*np.pi*220/rate)).astype(np.int16)
    samples=np.column_stack([tone,tone])
    if kind=="flip":
        samples[4*rate:9*rate//2,1]*=-1
    if kind=="short":
        samples=samples[:rate//4]
    if kind=="pan":
        samples[:,1]=0
    if kind=="single":
        samples=tone
    if kind=="hot":
        samples[:100]=32767
    out=BytesIO()
    sf.write(out,samples,rate,format="MP3" if kind=="mp3" else "WAV")
    return out.getvalue()


def test_absolute_pcm_and_repaired_b() -> None:
    r=measure(Question(question="sao gop mono lai mat tieng",aligned=True),wav(),wav("fixed",48000),3.,4.)
    assert r.listen_window==[4.,4.5]
    stereo,mono,fixed,fold=[sf.read(BytesIO(b64decode(c.wav)))[0] for c in r.clips]
    assert stereo.shape==(8000,2) and np.any(stereo) and not np.any(mono)
    assert np.any(fixed) and np.array_equal(fold,fixed)
    assert r.observations[1].value==0 and r.observations[3].value>0
    assert measure(Question(question="Sửa gì trước?"),wav(),b"",0,None).scope=="mono"


@pytest.mark.parametrize("kind",["short","single"])
def test_insufficient(kind: str) -> None:
    assert measure(Question(question="mono"),wav(kind),b"",0,None).missing_inputs


def test_boundaries() -> None:
    def ask(text: str, a: bytes, b: bytes=b""):
        return measure(Question(question=text),a,b,0,None)
    assert ask("mono",wav("pan")).observations[1].value>0
    assert ask("kick",wav()).missing_inputs
    assert "im lặng" in ask("đỉnh",wav(level=0)).summary
    assert ask("peak",wav("hot")).observations[0].value<0
    assert ask("LUFS",wav("short")).observations[0].value is None
    assert ask("giây 14",wav()).missing_inputs
    assert ask("mono",wav(),wav()).missing_inputs
    with pytest.raises(ValueError):
        ask("mono",b"bad")
    if supports_mp3():
        assert ask("peak",wav("mp3")).observations
    diff=measure(Question(question="đỉnh",aligned=True),wav(),wav(level=.5*10**(-6/20)),0,None)
    assert diff.observations[1].value-diff.observations[0].value==pytest.approx(-6,abs=.002)
