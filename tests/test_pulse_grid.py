from io import BytesIO

import numpy as np
import pytest
import soundfile as sf

from coach.audio import analyze
from coach.musical_analysis import fit_pulse, onset_times


def click_wav(rate: int, times: np.ndarray, stereo: bool = False) -> bytes:
    length = round((times[-1] + .2) * rate)
    result = np.zeros(length)
    t = np.arange(round(.035 * rate)) / rate
    click = .4 * np.sin(2 * np.pi * 800 * t) * np.exp(-t * 90)
    for onset in times:
        start = round(onset * rate)
        result[start:start+len(t)] += click
    output = BytesIO()
    sf.write(output, np.column_stack((result, -result)) if stereo else result, rate, format="WAV", subtype="PCM_16")
    return output.getvalue()


@pytest.mark.parametrize("rate,bpm", [(8000, 60), (16000, 93), (44100, 127), (48000, 180)])
def test_known_pulse_with_leading_silence_and_missing_beat(rate: int, bpm: int) -> None:
    stamps = .237 + np.delete(np.arange(13), 5) * 60 / bpm
    report = analyze(click_wav(rate, stamps, stereo=True))
    times = onset_times(report)
    assert len(times) == len(stamps)
    grid = fit_pulse(times)
    assert grid is not None and grid.matched == len(stamps)
    assert grid.bpm == pytest.approx(bpm, abs=.3)
    assert grid.origin_s == pytest.approx(stamps[0], abs=.012)


@pytest.mark.parametrize("times", [
    [], [0, .5, 1], [0, .5, .5, 1], [0, .5, 1, np.nan],
    [0, .35, 1, 1.35, 2, 2.35, 3], [0, .5, 1, 1.5, 2, 5, 5.5, 6],
    [0, .5, 1, 1.5, 2, 2.42, 2.84, 3.26, 3.68],
])
def test_withhold_grid(times: list[float]) -> None:
    assert fit_pulse(np.array(times)) is None


def test_preview_click_alignment_headroom_and_cut_tail() -> None:
    from coach.rhythm_preview import click_preview
    rate = 8000
    origin = .237
    samples = np.zeros((rate*10, 2))
    samples[::rate] = [1.4, -1.4]
    f = BytesIO()
    sf.write(f, samples, rate, format="WAV", subtype="FLOAT")
    report = analyze(f.getvalue())
    full, _ = sf.read(BytesIO(click_preview(report, 120, origin, 0)))
    assert full.shape == (8*rate, 2)
    assert abs(full).max() <= .94
    click_start = round(rate*origin)
    assert abs(full[1:click_start]).max() == 0
    assert abs(full[click_start:click_start+200]).max() > .15
    excerpt, _ = sf.read(BytesIO(click_preview(report, 120, origin, origin+.01)))
    np.testing.assert_array_equal(excerpt[:rate], full[round((origin+.01)*rate):round((origin+.01)*rate)+rate])
    np.testing.assert_allclose(report.samples, samples, atol=1e-7)
    short, _ = sf.read(BytesIO(click_preview(report, 120, 0, 9.99)))
    assert len(short) == 80
    for bpm, offset, start in [(0,0,0), (120,-1,0), (120,0,10)]:
        with pytest.raises(ValueError):
            click_preview(report, bpm, offset, start)


def test_learner_can_edit_and_audition_grid(tmp_path) -> None:
    from pathlib import Path
    from shutil import copyfile
    from unittest.mock import patch
    from streamlit.testing.v1 import AppTest

    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    data = click_wav(16000, .23 + np.arange(12)*.5)
    with patch("streamlit.file_uploader", return_value=BytesIO(data)):
        app = AppTest.from_file(str(entry), default_timeout=20).run()
        app.button(key="studio-page-Audio Analyzer").click().run(timeout=30)
        next(s for s in app.selectbox if s.label == "Chọn phép đo").set_value("Nhịp và beat grid").run()
        assert any("12/12 onset" in m.value for m in app.markdown)
        next(b for b in app.checkbox if b.label == "Nghe thử với metronome").check().run()
        assert len(app.get("audio")) == 2
        next(n for n in app.number_input if n.label == "BPM của grid").set_value(60.).run()
        next(n for n in app.number_input if n.label == "Nghe từ giây").set_value(2.).run()
        assert not app.exception and not app.error
