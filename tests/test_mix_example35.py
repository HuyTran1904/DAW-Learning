from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

from coach.mix_examples import LESSONS, RATE, SECONDS, render


def amplitude(x: np.ndarray, start: float, end: float, low: int, high: int) -> float:
    samples = x[round(start * RATE):round(end * RATE)]
    hz = np.fft.rfftfreq(len(samples), 1 / RATE)
    spectrum = np.fft.rfft(samples * np.hanning(len(samples))) / len(samples)
    return float(np.linalg.norm(spectrum[(hz >= low) & (hz <= high)]))


def test_eq_and_deesser_leave_the_other_component_untouched() -> None:
    a, b = render("ff-q-dynamic")
    np.testing.assert_array_equal(a[18000:36000], b[18000:36000])
    for hz, ratio in [(220, 1), (2640, 4)]:
        assert amplitude(b, .04, .44, hz, hz) == pytest.approx(
            ratio * amplitude(a, .04, .44, hz, hz), rel=1e-5)
    a, b = render("ff-ds-split")
    for band, ratio in [((200, 240), 4), ((5500, 10500), 1)]:
        assert amplitude(b, .2, .36, *band) == pytest.approx(
            ratio * amplitude(a, .2, .36, *band), rel=.001)
    np.testing.assert_array_equal(a[:4000], b[:4000])


def test_attack_changes_transient_relative_to_body() -> None:
    a, b = render("ff-c-attack")
    def contrast(x: np.ndarray) -> float:
        return float(np.std(x[:480]) / np.std(x[2800:5500]))
    assert contrast(b) > 2 * contrast(a)


def test_reverb_changes_different_parts_of_the_same_signal() -> None:
    a, b = render("ff-r-ducking")
    assert np.std(a[2500:8000] - b[2500:8000]) > .01
    np.testing.assert_array_equal(a[12000:36000], b[12000:36000])
    c, fast = render("ff-r-decay")
    d, dark = render("ff-r-post")
    np.testing.assert_array_equal(a, c)
    np.testing.assert_array_equal(a, d)
    np.testing.assert_array_equal(c[:9000], fast[:9000])
    np.testing.assert_array_equal(d[:700], dark[:700])
    def relative(x: np.ndarray, low: int, high: int) -> float:
        return amplitude(x, .5, 1.1, low, high) / amplitude(a, .5, 1.1, low, high)
    assert relative(fast, 150, 450) < .4
    assert relative(fast, 1800, 4200) == pytest.approx(1, abs=.02)
    assert relative(dark, 150, 450) == pytest.approx(1, abs=.02)
    assert relative(dark, 1800, 4200) < .3


@pytest.mark.parametrize("sid", LESSONS)
def test_on_demand_audio_is_local_repeatable_and_revocable(sid: str, tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    from coach import knowledge

    original = coach(Question(question="ôn kiến thức", previous="ref-" + sid), root=tmp_path)
    assert original.mix_prompt and not original.clips
    request = Question(question="Nghe ví dụ A/B", previous=original.topic, local=True)
    demo = coach(request, root=tmp_path)
    assert demo.sources == original.sources and demo.topic == original.topic
    assert not demo.model_id and not demo.listen_window and not demo.observations
    from coach.arrangement_listening import CUES
    from coach.fl_mix_listening import STEREO
    duration = 8 if sid in CUES else SECONDS
    assert demo.demo_seconds == duration and demo.mix_prompt == LESSONS[sid].prompt
    assert original.verify in demo.practice and "B trước rồi A" in demo.verify
    assert any("tổng hợp" in item for item in demo.limitations)
    for clip, expected in zip(demo.clips, render(sid), strict=True):
        rate, signal = wavfile.read(BytesIO(b64decode(clip.wav)))
        shape = (duration * RATE, 2) if sid in STEREO else (duration * RATE,)
        assert rate == RATE and signal.shape == shape
        assert signal.dtype == np.float32 and .1 < abs(signal).max() <= .5
        assert np.isfinite(signal).all()
        np.testing.assert_array_equal(signal, expected)
    knowledge.remove(sid, tmp_path)
    gone = coach(request, root=tmp_path)
    assert not gone.sources and not gone.clips and not gone.mix_prompt


def test_mix_request_has_no_access_to_an_ear_challenge_or_missing_files(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach

    for q in [Question(question="Nghe ví dụ A/B"),
              Question(question="Nghe ví dụ A/B", previous="ref-ff-c-attack", context="ear"),
              Question(question="Đo peak tại giây 1", previous="ref-ff-c-attack")]:
        answer = coach(q, root=tmp_path)
        assert not answer.mix_prompt and not answer.clips and not answer.demo_seconds
