from io import BytesIO

import numpy as np
import pytest
import soundfile as sf

from coach.audio import analyze
from coach.lesson_audio import MASTER_GUIDES, RATE, lesson_demo
from coach.lesson_checks import CHECKS
from coach.lesson_meter import measure_lesson_pair


@pytest.mark.parametrize("skill", [*MASTER_GUIDES, "mastering"])
def test_downloads_keep_pcm_and_exclude_gap(skill: str) -> None:
    demo = lesson_demo(CHECKS[skill].demo)
    original = analyze(demo)
    clips = measure_lesson_pair(demo)
    assert [clip.label for clip in clips] == ["A", "B"]
    for clip, start in zip(clips, (0, 9 * RATE // 4), strict=True):
        report = analyze(clip.wav)
        assert report.rate == RATE and report.subtype == "PCM_16"
        np.testing.assert_array_equal(report.samples, original.samples[start:start + 2 * RATE])
        assert clip.lufs == report.lufs
        assert clip.crest_db == pytest.approx(20 * np.log10(report.peak / report.rms))


def test_measurement_examples() -> None:
    a, b = measure_lesson_pair(lesson_demo("crest_factor"))
    assert a.peak_dbfs == pytest.approx(b.peak_dbfs, abs=.01)
    assert a.crest_db > b.crest_db + 7
    assert b.lufs > a.lufs + 7

    a, b = measure_lesson_pair(lesson_demo("intersample_peak"))
    assert a.peak_dbfs == b.peak_dbfs
    assert a.interpolated_dbfs - a.peak_dbfs == pytest.approx(0, abs=.02)
    assert b.interpolated_dbfs - b.peak_dbfs == pytest.approx(3.01, abs=.03)

    a, b = measure_lesson_pair(lesson_demo("limiter_chain"))
    assert b.peak_dbfs - a.peak_dbfs == pytest.approx(6, abs=.01)


def test_translation_and_tail_examples() -> None:
    a, b = measure_lesson_pair(lesson_demo("translation"))
    first, second = [abs(np.fft.rfft(analyze(x.wav).samples[RATE // 2:3 * RATE // 2, 0]))
                     for x in (a, b)]
    assert 20 * np.log10(second[110] / first[110]) == pytest.approx(-12, abs=.01)
    assert second[440] / first[440] == pytest.approx(1, abs=.001)
    a, b = measure_lesson_pair(lesson_demo("export_qc"))
    full, cut = [analyze(x.wav).samples for x in (a, b)]
    np.testing.assert_array_equal(full[:RATE], cut[:RATE])
    assert full[-RATE // 2:].any() and not cut[-RATE // 2:].any()


def test_invalid_duration_and_silent_pair() -> None:
    for seconds in (2, 4.25):
        wav = BytesIO()
        sf.write(wav, np.zeros(int(seconds * RATE)), RATE, format="WAV", subtype="PCM_16")
        if seconds == 2:
            with pytest.raises(ValueError, match="250 ms"):
                measure_lesson_pair(wav.getvalue())
        else:
            for clip in measure_lesson_pair(wav.getvalue()):
                assert clip.lufs is clip.rms_dbfs is clip.peak_dbfs is clip.crest_db is None
                assert clip.interpolated_dbfs is None
