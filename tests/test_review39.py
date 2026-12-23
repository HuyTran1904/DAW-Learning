"""Six analytical cases per input. Phase seed 39, 120 BPM, PPQ 500 = 1 ms/tick."""
from io import BytesIO
from math import log10, pi

import mido
import numpy as np
import pytest
import soundfile as sf

from api.review import Submission, review

# Independent expected offsets in ms, spans in semitones, deviations in cents,
# amplitude ratios and count of coincident quarter-second blocks.
CASES = {
    "correct": (0, 7, 0, 1., 0),
    "controlled": (60, 19, 80, 2., 4),
    "boundary": (119, 1, 50, 1.01, 1),
    "creative": (32, 14, -35, .5, 3),
    "revision": (12, 8, 10, 1.1, 2),
}


def smf(pitches: tuple[int,...], shift: int=0) -> bytes:
    song=mido.MidiFile(ticks_per_beat=500)
    track=song.add_track()
    for i,pitch in enumerate(pitches):
        track.append(mido.Message("note_on", note=pitch, velocity=84, time=shift if not i else 0))
    for i,pitch in enumerate(pitches):
        track.append(mido.Message("note_off", note=pitch, time=1000 if not i else 0))
    stream=BytesIO()
    song.save(file=stream)
    return stream.getvalue()


def tone(freq: float) -> np.ndarray:
    phase=np.random.default_rng(39).uniform(0,2*pi)
    return .15*np.sin(2*pi*freq*np.arange(16000)/16000+phase)


def wave(samples: np.ndarray, rate: int=16000) -> bytes:
    data=BytesIO()
    sf.write(data,samples,rate,format="WAV",subtype="PCM_24")
    return data.getvalue()


@pytest.mark.parametrize("kind",["groove","reference","melody","voicing","lowend","vocal","arrangement"])
@pytest.mark.parametrize("case",[*CASES,"missing"])
def test_oracle(kind: str,case: str) -> None:
    q=Submission(kind=kind,aligned=True,hook=1,length=1,genre="Pop R&B")
    if case=="missing":
        a={"reference":smf((36,)),"melody":wave(tone(440)),
           "lowend":wave(tone(80)),"vocal":wave(tone(440))}.get(kind,b"")
        with pytest.raises(ValueError,match="mốc|Kích thước"):
            review(q,a)
        return
    ms,span,cents,ratio,blocks=CASES[case]
    b=b""
    tolerance=.001
    if kind in ("groove","reference"):
        a=smf((36,),ms)
        if kind=="reference":
            b=smf((36,))
        expected=ms
    elif kind=="voicing":
        a=smf((60,60+span))
        expected=span
    elif kind=="melody":
        a,b=wave(tone(440*2**(cents/1200))),smf((69,))
        expected,tolerance=abs(cents),3
    elif kind=="arrangement":
        a=wave(np.r_[tone(440),ratio*tone(440)])
        expected=20*log10(ratio)
    else:
        freq=80 if kind=="lowend" else 440
        n=blocks*4000
        a=wave(tone(freq))
        b=wave(np.r_[tone(freq)[:n],tone(3000)[n:]])
        expected=blocks/4
    result=review(q,a,b)
    assert result.metric and result.metric.value == pytest.approx(expected,abs=tolerance)
    assert result.limitation and result.action and result.evidence and result.listen
    if case=="creative":
        explanation=(result.evidence+" "+result.action).lower()
        assert not any(label in explanation for label in ("phải sửa","chắc chắn sai","thiếu năng khiếu","/100"))
        assert any(action in explanation for action in ("thử","nghe","solo","so "))


@pytest.mark.parametrize("kind",["lowend","vocal"])
def test_inversion_exchange_level_silence_and_alignment(kind: str) -> None:
    q=Submission(kind=kind,aligned=True,length=1)
    a=wave(tone(80))
    b=wave(-tone(80)*.4)
    for left,right in ((a,a),(a,b),(b,a)):
        result=review(q,left,right)
        assert result.metric and result.metric.value==1
    for other in (wave(tone(80),32000),wave(tone(80)[:-1]),wave(np.zeros(16000)),
                  wave(np.column_stack([tone(80),tone(80)]))):
        with pytest.raises(ValueError,match="Xuất|im lặng"):
            review(q,a,other)
    with pytest.raises(ValueError,match="mốc"):
        review(q.model_copy(update={"aligned":False}),a,b)
