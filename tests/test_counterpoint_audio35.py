"""Check the rendered WAV against the lesson, independently of the displayed notes."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
import pytest
from scipy.io import wavfile

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge


def check_line(signal: NDArray[np.float32], rate: int, expected: list[int]) -> None:
    for part, midi in zip(np.split(signal, len(expected)), expected, strict=True):
        if midi == 0:
            assert not np.any(part)
            continue
        spectrum = np.abs(np.fft.rfft(np.hanning(len(part)) * part, n=rate))
        assert np.argmax(spectrum) == pytest.approx(440 * 2**((midi-69)/12), abs=1)


@pytest.mark.parametrize(("topic", "base", "first", "second"), [
    ("voices", [60,62,64], [67,65,67], [67,53,67]),
    ("weak", [48,48,52,52], [64,65,67,67], [64,0,67,67]),
    ("four", [48]*4, [64,65,67,69], [64,67,64,69]),
    ("sync", [53,53,55,55], [0,60,60,59], [0,60,60,59]),
])
def test_two_parts_and_solos(tmp_path: Path, topic: str, base: list[int], first: list[int],
                             second: list[int]) -> None:
    sid = "omt-" + topic
    q = Question(question="ôn kiến thức", previous="ref-" + sid)
    reply = coach(q, root=tmp_path)
    assert reply.topic == q.previous and reply.demo_seconds == 3
    assert not reply.listen_window and not reply.observations
    assert len(reply.clips) == 5 and reply.verify and reply.limitations
    signals = []
    for clip in reply.clips:
        rate, signal = wavfile.read(BytesIO(b64decode(clip.wav)))
        assert signal.shape == (3*rate,) and signal.dtype == np.float32
        assert np.isfinite(signal).all() and .1 < abs(signal).max() < .9
        assert clip.score and len(clip.score.melody) == len(clip.score.base) == len(base)
        signals.append(signal)
    mix_a, mix_b, melody_a, melody_b, bass = signals
    np.testing.assert_array_equal(mix_a, melody_a + bass)
    np.testing.assert_array_equal(mix_b, melody_b + bass)
    check_line(bass, rate, base)
    check_line(melody_a, rate, first)
    check_line(melody_b, rate, second)
    if topic == "sync":
        # Same pitch, but only B articulates at the start of the second measure.
        boundary = rate * 3 // 2
        assert abs(melody_a[boundary:boundary+rate//500]).max() > .08
        assert abs(melody_b[boundary:boundary+rate//500]).max() < .04
        assert reply.clips[0].score.melody[2] == "Ngân Đô4"
        assert reply.clips[1].score.melody[2] == "Đô4"
    assert coach(q, root=tmp_path).clips == reply.clips
    knowledge.remove(sid, tmp_path)
    assert not coach(q, root=tmp_path).clips


def test_counterpoint_does_not_interfere_with_other_contexts(tmp_path: Path) -> None:
    ear = coach(Question(question="Đối âm 2:1 là gì?", context="ear"), root=tmp_path)
    assert not ear.clips and not ear.demo_seconds
    missing = coach(Question(question="Đo mono ở giây 1", previous="ref-omt-sync"), root=tmp_path)
    assert not missing.clips and not missing.demo_seconds
