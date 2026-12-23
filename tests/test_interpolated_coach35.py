"""Deliberately phase-offset 1/4-rate sinusoid with independently known maxima."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

pytest.importorskip("fastapi")
from api.coaching import coach, needs_audio, Question


def signal(gain: float = 1.) -> bytes:
    rate = 48000
    n = np.arange(rate * 4)
    # Peaks sit midway between samples. Smoothly approach a plateau away from
    # both selection edges and the resampler's internal block boundary.
    envelope = np.clip(1.25 - np.abs(n / rate - 2) * 2, 0, 1)
    wave = .8 * gain * envelope * np.sin(np.pi * (n / 2 + .25))
    buf = BytesIO()
    sf.write(buf, np.column_stack((.25 * wave, wave)), rate, format="WAV", subtype="FLOAT")
    return buf.getvalue()


@pytest.fixture(scope="module")
def index(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("peak_coach")


@pytest.mark.parametrize("words", ["true peak", "đỉnh nội suy", "intersample peak", "đỉnh giữa các mẫu", "dBTP"])
def test_interpolation_and_sample_are_labeled_and_bound_to_the_selection(words: str, index: Path) -> None:
    q = Question(question=f"Đo {words} từ 1 đến 3 giây", aligned=True)
    assert needs_audio(q)
    result = coach(q, signal(), signal(.5), root=index)
    assert result.topic == "intersample"
    assert result.listen_window == [1., 3.]
    assert result.sources[0].id.startswith("itu-1770:")
    assert result.observations and all((m.start, m.end) == (1., 3.) for m in result.observations)
    metrics = {m.id: m.value for m in result.observations}
    for name, amplitude in (("A", .8), ("B", .4)):
        assert metrics[name + ".peak"] == pytest.approx(20*np.log10(amplitude / np.sqrt(2)), abs=.01)
        assert metrics[name + ".interpolated"] == pytest.approx(20*np.log10(amplitude), abs=.03)
    assert "4×" in result.summary and "hiệu chuẩn" in str(result.limitations)
    assert all(m.unit == "dBFS" for m in result.observations)
    assert len(result.clips) == 2 and result.verify
    for clip in result.clips:
        assert sf.info(BytesIO(b64decode(clip.wav))).frames == 2*48000


def test_remeasure_interpolation_does_not_reuse_the_previous_wav(index: Path) -> None:
    q = Question(question="Đo true peak file này từ 1 đến 3 giây")
    a = coach(q, signal(), root=index)
    again = Question(question="Tại sao lại như vậy?", previous=a.topic, marker=a.listen_window)
    assert needs_audio(again)
    b = coach(again, signal(.5), root=index)
    assert b.topic == a.topic == "intersample"
    assert b.observations[1].value == pytest.approx(a.observations[1].value - 6.0206, abs=.01)
    assert not coach(again, root=index).observations
    assert "nội suy" in b.explanation
    assert "A.interpolated" in b.claims[0].evidence


def test_no_invented_intersample_reading_for_silence_or_definition(index: Path) -> None:
    q = Question(question="True peak là gì?")
    assert not needs_audio(q)
    assert not coach(q, signal(), root=index).observations
    silent = coach(Question(question="Đo true peak"), signal(0.), root=index)
    assert silent.missing_inputs and not silent.clips
    regular = coach(Question(question="Đo đỉnh mẫu"), signal(), root=index)
    assert [o.id for o in regular.observations] == ["A.peak"]
    assert regular.topic == "peak"

def test_requested_peak_overrides_goal_and_requires_a_wav(index: Path) -> None:
    absent = coach(Question(question="Đo true peak"), root=index)
    assert absent.missing_inputs and not absent.observations
    goal = Question(question="Tôi nên sửa gì trước?", goal="Đo đỉnh nội suy")
    assert coach(goal, signal(), root=index).topic == "intersample"
    sample = goal.model_copy(update={"question": "Đo đỉnh mẫu"})
    assert coach(sample, signal(), root=index).topic == "peak"
    lesson = Question(question="Đỉnh nội suy khác đỉnh mẫu thế nào trong tiêu chuẩn phát sóng?")
    assert not needs_audio(lesson)
    assert coach(lesson, signal(), root=index).scope == "knowledge"
