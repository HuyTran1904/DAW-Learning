from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

pytest.importorskip("fastapi")
from api.coaching import Question, coach, kb


def test_two_inversions_and_followup(tmp_path: Path) -> None:
    reply = coach(Question(question="Hợp âm C/E và C/G khác gì?"), root=tmp_path)
    assert "đảo một" in reply.explanation and "đảo hai" in reply.explanation
    assert len(reply.clips) == 3
    assert not reply.listen_window and not reply.observations
    assert reply.scope == "knowledge" and reply.demo_seconds == 2
    # C3, E3 and G3 are the isolated basses. The upper notes stay C4/E4/G4.
    for clip, fundamental in zip(reply.clips, [130.813,164.814,195.998], strict=True):
        y, rate = sf.read(BytesIO(b64decode(clip.wav)))
        assert len(y) == 2 * rate and np.max(np.abs(y)) < 0.6
        assert y[0] == pytest.approx(0) and y[-1] == pytest.approx(0)
        def peak(x: np.ndarray) -> float:
            return np.argmax(abs(np.fft.rfft(x, n=rate*4))) / 4
        assert peak(y[:rate//2]) == pytest.approx(fundamental, abs=0.4)
        spectrum = abs(np.fft.rfft(y[rate:], n=rate*4))
        for hz in (fundamental, 261.626,329.628,391.995):
            assert spectrum[round(hz*4)] > 0.55 * spectrum.max()
    follow = Question(question="Giải thích đơn giản hơn",previous=reply.topic)
    again = coach(follow, root=tmp_path)
    assert again.clips == reply.clips and again.topic == reply.topic
    kb.remove("mt-invertedtriads", tmp_path)
    assert not coach(follow, root=tmp_path).clips


@pytest.mark.parametrize("text,expected",[
    ("Hợp âm B♭m/D♭", "đảo một"),
    ("Thế đảo F#/C#", "đảo hai"),
    ("Hợp âm C/F# có phải thế đảo không?", "ngoài"),
    ("Thế đảo C/Eb", "ngoài"),
    ("Hợp âm Dm/A", "đảo hai"),
    ("Hợp âm C/D", "ngoài"),
])
def test_spelling(text: str, expected: str, tmp_path: Path) -> None:
    reply = coach(Question(question=text),root=tmp_path)
    assert expected in reply.explanation and len(reply.clips) == 2
    assert any(c.text == reply.explanation and c.evidence == [reply.sources[0].id] for c in reply.claims)


def test_no_audio_claims_or_ear_leak(tmp_path: Path) -> None:
    for question in [
        Question(question="Thế đảo C/E",context="ear"),
        Question(question="Hợp âm đảo là gì?"),
        Question(question="Nhịp 3/4 hay 6/8?"),
        Question(question="Hợp âm Cmaj7/E"),
        Question(question="So sánh A/B"),
        Question(question="Hợp âm C/E và D/F#"),
        Question(question="Em chưa hiểu",previous="ref-bass-invented"),
    ]:
        answer = coach(question,root=tmp_path)
        assert not answer.clips and not answer.observations
