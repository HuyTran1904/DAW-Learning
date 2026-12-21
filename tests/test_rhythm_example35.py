"""Measure the audio independently from the grid metadata."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge


@pytest.mark.parametrize(("sid", "steps", "pulse", "first", "second"), [
    ("omt-three-two", 24, 3, [1,10,19], [1,9,17]),
    ("mt-meter", 12, 1, [1,3,5,7,9,11], [1,4,7,10]),
    ("lm-praxis", 12, 4, [1,5,9], [1,4,7,10]),
    ("lm-single-ladies", 16, 2, [9], [11]),
    ("lm-backbeats", 16, 4, [1,9], [5,13]),
    ("lm-get-up-stand-up", 16, 4, [1,5,9,13], [3,7,11,15]),
    ("lm-make-beats", 16, 8, [], [5]),
])
def test_heard_beats_and_highlights(sid: str, steps: int, pulse: int, first: list[int],
                                    second: list[int], tmp_path: Path) -> None:
    q = Question(question="ôn kiến thức", previous="ref-" + sid)
    answer = coach(q, root=tmp_path)
    assert answer.topic == q.previous and answer.demo_seconds == 3
    assert not answer.observations and not answer.listen_window and len(answer.clips)==2
    assert any("tổng hợp" in line for line in answer.limitations)
    for clip, expected in zip(answer.clips, (first, second), strict=True):
        rate, signal = wavfile.read(BytesIO(b64decode(clip.wav)))
        assert rate == 24000 and len(signal) == rate * 3 and signal.dtype == np.float32
        assert np.isfinite(signal).all() and .1 < np.max(abs(signal)) < .95
        frames = signal.reshape(steps, -1)
        assert np.all(frames[:, -100:] == 0)
        # Low drum and brighter accent occupy disjoint bands.
        power = abs(np.fft.rfft(frames, axis=1))**2
        hz = np.fft.rfftfreq(frames.shape[1], 1 / rate)
        for band, positions in [(hz < 200, list(range(1, steps+1, pulse))), (hz > 400, expected)]:
            energy = power[:, band].sum(axis=1) / frames.shape[1]**2
            assert (np.flatnonzero(energy > 0.0001) + 1).tolist() == positions
        assert clip.grid.steps == steps and clip.grid.every == pulse
        assert clip.grid.accents == expected
    again = coach(Question(question="Giải thích đơn giản hơn", previous=answer.topic), root=tmp_path)
    assert again.clips == answer.clips
    knowledge.remove(sid, tmp_path)
    assert not coach(q, root=tmp_path).clips


def test_rhythm_is_not_an_abx_answer_or_a_recording(tmp_path: Path) -> None:
    ear = coach(Question(question="Backbeat", context="ear"), root=tmp_path)
    assert not ear.clips and not ear.demo_seconds
    missing = coach(Question(question="Đo mono ở giây 1", previous="ref-lm-backbeats"), root=tmp_path)
    assert not missing.clips and missing.scope == "missing"
