from io import BytesIO
import numpy as np
import soundfile as sf
from api.mix_coach import Question,measure


def test_stationary_detail() -> None:
    q=Question(question="Đo hai đỉnh phổ",guided=True,daw="FL Studio")
    t=np.arange(96000)/48000
    one=.2*np.sin(2*np.pi*406*t)
    other=.3*np.sin(2*np.pi*417*t)
    def run(samples: np.ndarray):
        buf=BytesIO()
        sf.write(buf,samples,48000,format="WAV")
        return measure(q,buf.getvalue(),b"",0,None)
    a=run(one+other)
    assert [(p.value,p.unit) for p in a.observations]==[(417.,"Hz"),(406.,"Hz")]
    assert a.limitations and a.verify
    for x in (one,one[:20000],np.zeros_like(one)):
        assert run(x).scope=="missing"
