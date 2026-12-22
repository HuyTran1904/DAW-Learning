"""Check the pitches and timing independently of each exercise's UI labels."""
from pathlib import Path

import numpy as np
import pytest

from coach.harmony_listening import STUDIES
from coach.mix_examples import RATE, SECONDS, render
from coach.rhythm_example import EXAMPLES


def level(segment: np.ndarray, midi: int) -> float:
    hz = 440 * 2 ** ((midi - 69) / 12)
    wave = np.exp(-2j * np.pi * hz * np.arange(len(segment)) / RATE)
    return float(abs(np.dot(segment * np.hanning(len(segment)), wave)) / len(segment))


@pytest.mark.parametrize("sid", STUDIES)
def test_score_matches_duration_and_has_an_audible_change(sid: str) -> None:
    study = STUDIES[sid]
    a, b = render(sid)
    assert len(study.a.labels) == len(study.b.labels)
    assert 2 <= len(study.a.labels) <= 8
    assert (RATE * SECONDS) % len(study.a.labels) == 0
    for signal in (a, b):
        assert signal[0] == signal[-1] == 0
        assert np.max(abs(np.diff(signal))) < .15
    assert np.std(a - b) > .01


@pytest.mark.parametrize("sid, step, n, first, second", [
    ("tonicize", 1, 4, 65, 66),
    ("apply", 1, 3, 67, 68),
    ("irregular", 2, 3, 45, 53),
    ("diminished", 0, 2, 53, 54),
    ("naples", 1, 4, 60, 61),
    ("altered", 0, 2, 69, 68),
    ("fourths", 1, 2, 58, 62),
    ("scales", 5, 8, 71, 70),
    ("impression", 2, 4, 65, 66),
])
def test_changed_pitch(sid: str, step: int, n: int, first: int, second: int) -> None:
    a, b = [np.split(audio, n)[step] for audio in render("mtlab-" + sid)]
    assert level(a, first) > 4 * level(b, first)
    assert level(b, second) > 4 * level(a, second)


def test_pivot_resolves_differently_and_clave_rotates_whole_bars() -> None:
    a, b = [np.split(audio, 2) for audio in render("mtlab-enharmonic")]
    np.testing.assert_array_equal(a[0], b[0])
    assert level(a[1], 48) > .01 and level(b[1], 45) > .01
    first, second = EXAMPLES["mtlab-clave"].versions
    assert first.hits == (1, 4, 7, 11, 13)
    assert set(second.hits) == {(n + 7) % 16 + 1 for n in first.hits}


def test_api_returns_the_selected_score_only_on_request(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    q = Question(question="Nghe ví dụ A/B", previous="ref-mtlab-tonicize")
    result = coach(q, root=tmp_path)
    assert [clip.harmony for clip in result.clips] == [
        ["C", "Dm", "G", "C"], ["C", "D7", "G", "C"]]
    assert not coach(Question(question="ôn kiến thức", previous=q.previous), root=tmp_path).clips


def test_trap_inversion_and_reggaeton_attacks() -> None:
    a, b = (np.split(x, 4) for x in render("fl-style-trap-keys"))
    np.testing.assert_array_equal(a[0], b[0])
    assert level(a[1], 53) > 10*level(b[1], 53)
    # Low F in A already contains its octave at 16% of the fundamental.
    assert level(a[1], 65) / level(b[1], 65) == pytest.approx(.16, abs=.005)
    for pitch in (57, 60):
        assert level(b[1], pitch) > .02
    a, b = render("fl-style-dem")
    parts = np.split(b, 8)
    for i, note in enumerate((36, 36, 36, 40, 40, 40, 43, 43)):
        assert level(parts[i], note) > .02
        assert (parts[i][0] == parts[i-1][-1] == 0) == (i in (0, 3, 6))
    np.testing.assert_array_equal(np.split(a, 8)[:3], parts[:3])
