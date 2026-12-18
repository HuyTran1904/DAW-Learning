from datetime import date
from pathlib import Path

import numpy as np
import pytest

from coach.ear_training import attempts, difficulty, due_reviews
from coach.imitation import PITCH, TAPS, assess, evidence, exercise, save_result
from coach.settings_ui import erase_library
from test_audio import wav


def taps(starts: list[float]) -> bytes:
    samples = np.zeros(48000*4)
    for start in starts:
        pos = round(start*48000)
        samples[pos:pos+960] = .3*np.sin(2*np.pi*600*np.arange(960)/48000)
    return wav(samples)


def test_taps_ignore_start_but_keep_drift_and_missing_notes() -> None:
    task = exercise(TAPS, 0, 0)
    assert assess(task, taps([.65, 1.15, 1.65, 2.15])).passed
    late = assess(task, taps([.65, 1.15, 1.65, 2.31]))
    assert not late.passed and "+160 ms" in late.evidence
    assert not assess(task, taps([.2, .7, 1.2])).passed
    assert not assess(task, taps([.2, .7, 1.2, 1.7, 2.2])).passed


def test_pitch_needs_consistency_and_correct_octave() -> None:
    t = np.arange(48000)/48000
    for level, cents in enumerate((40, 28, 15)):
        task = exercise(PITCH, 0, level)
        assert assess(task, wav(.2*np.sin(2*np.pi*220*2**(cents/1200)*t))).passed
        assert not assess(task, wav(.2*np.sin(2*np.pi*440*t))).passed
        assert not assess(task, wav(.2*np.sin(2*np.pi*np.where(t<.5, 200, 240)*t))).passed


@pytest.mark.parametrize("topic", [PITCH, TAPS])
def test_exercise_replay_and_history(tmp_path: Path, topic: str) -> None:
    path = tmp_path / "practice.sqlite3"
    for level in range(3):
        for index in range(3):
            task = exercise(topic, index, level)
            result = assess(task, task.wav())
            assert result.passed
            if level == 0:
                assert save_result(path, task, result)
                assert not save_result(path, task, result)
                assert evidence(path, topic)[index] == result.evidence
    assert difficulty(attempts(path, topic)) == 1
    assert due_reviews(path, date.max)[0][1] == topic
    with pytest.raises(ValueError):
        assess(task, wav(np.zeros(48000)))
    erase_library(path)
    assert not evidence(path, topic)


def test_pitch_preview_preserves_gaps_and_target(tmp_path: Path) -> None:
    import csv
    from coach.audio import analyze
    from coach.imitation import comparison_audio, trace_csv
    task = exercise(PITCH, 0, 0)
    t = np.arange(48000*3)/48000
    tone = .2*np.sin(2*np.pi*440*t)
    tone[(t>1) & (t<2)] = 0
    data = wav(np.column_stack([tone, -tone]))
    result = assess(task, data)
    rows = list(csv.DictReader(trace_csv(task, result).decode("utf-8-sig").splitlines()))
    assert len(rows) == len(result.points)
    assert float(rows[3]["error_cent"]) == pytest.approx(1200, abs=1)
    assert float(rows[3]["target_hz"]) == 220
    a, b = [analyze(x) for x in comparison_audio(task, result, data)]
    assert a.samples.shape == b.samples.shape
    assert np.isclose(a.peak, b.peak, atol=.00004)
    assert not b.samples[53000:89000].any()
    for r, hz in ((a, 440), (b, 220)):
        assert np.argmax(abs(np.fft.rfft(r.samples[:48000, 0]))) == hz
    path = tmp_path/"trace.db"
    assert save_result(path, task, result)
    assert evidence(path, PITCH) == {0: result.evidence}


def test_tap_guide_and_csv_only_pair_equal_counts() -> None:
    import csv
    from coach.audio import analyze
    from coach.imitation import comparison_audio, trace_csv
    from coach.musical_analysis import onset_times
    task = exercise(TAPS, 0, 0)
    for times in ([.65, 1.15, 1.65, 2.31], [.65, 1.15, 1.65]):
        data = taps(times)
        result = assess(task, data)
        rows = list(csv.DictReader(trace_csv(task, result).decode("utf-8-sig").splitlines()))
        if len(times) == 4:
            assert float(rows[-1]["error_ms"]) == 160
            assert float(rows[-1]["target_s"]) == 2.15
        else:
            assert all(not row["target_s"] and not row["error_ms"] for row in rows)
        a, b = [analyze(x) for x in comparison_audio(task, result, data)]
        assert a.samples.shape == b.samples.shape
        np.testing.assert_allclose(onset_times(b), [.65, 1.15, 1.65, 2.15], atol=.011)
