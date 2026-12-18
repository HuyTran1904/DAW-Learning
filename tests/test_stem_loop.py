from io import BytesIO
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.stem_loop import stem_loop
from tests.test_stems import recording


BAND = "60–250 Hz"


def tone(hz: int, rate: int = 16000, gain: float = .8) -> np.ndarray:
    return gain * np.sin(2*np.pi*hz*np.arange(rate)/rate)


def wav(x: np.ndarray, rate: int = 16000) -> bytes:
    out = BytesIO()
    sf.write(out, x, rate, format="WAV", subtype="FLOAT")
    return out.getvalue()


def test_energy_sum_polarity_and_local_change() -> None:
    x = tone(100)
    y = x.copy()
    y[4000:8000] *= -1
    y[8000:12000] = tone(160)[8000:12000]
    y[12000:] = 0
    loop = stem_loop(wav(x), wav(y), 0, 1, BAND)
    a, b = [sf.read(BytesIO(clip))[0] for clip in loop.clips]
    assert loop.gain_db < 0
    assert np.max(abs(a+b)) == pytest.approx(.85)
    assert np.max(abs(a[4000:8000]+b[4000:8000])) == 0
    same, opposite, different, silent = loop.rows
    assert same.original_db == pytest.approx(3.0103, abs=.001)
    assert opposite.original_db == -120 and opposite.start == .25
    assert opposite.trimmed_db == pytest.approx(10*np.log10((1-10**(-3/20))**2/2))
    assert different.original_db == pytest.approx(0, abs=.001)
    assert silent.original_db is None and silent.trimmed_db is None


def test_channel_mapping_and_mixed_rates() -> None:
    x = tone(100)
    a, b = wav(x), wav(np.column_stack((x, -x)))
    result = stem_loop(a, b, .25, .9, BAND)
    assert len(result.rows) == 2 and result.rows[0].original_db == pytest.approx(0.)
    assert all(sf.read(BytesIO(clip))[0].shape == (10400, 2) for clip in result.clips)
    other = wav(tone(100, 44100), 44100)
    assert not stem_loop(a, other, 0, 1, BAND).rows
    assert stem_loop(a, a, 0, .25, "250–500 Hz").rows[0].original_db is None
    for start, end in [(-1, 0), (0, .1), (.25, 1.5), (0, 5)]:
        with pytest.raises(ValueError):
            stem_loop(a, a, start, end, BAND)


def test_switch_stems_and_select_window(isolated_app: str) -> None:
    app = AppTest.from_file(isolated_app, default_timeout=20).run()
    files = [recording("kick.wav", 100), recording("bass.wav", 150)]
    with patch("streamlit.file_uploader", return_value=files):
        app.radio(key="page").set_value("Phân tích stem").run()
        app.checkbox[0].check().run()
        assert not app.exception and len(app.dataframe[-1].value) == 4
        app.checkbox[1].check().run()
        app.number_input[0].set_value(.5).run()
        assert not app.exception and len(app.dataframe[-1].value) == 2
        assert any("A · 2. bass.wav" in text.value for text in app.text)


def test_fractional_loop_start_and_recheck_keep_fixed_time() -> None:
    from coach.audio import analyze
    from coach.grading import recheck_stems

    x = tone(100, gain=.2)
    first = wav(x)
    assert len(stem_loop(first, first, .33, .58, BAND).rows) == 1
    bass = x.copy()
    bass[:8000] *= .5
    bass[8000:] *= 3
    stems = {"kick": analyze(first), "808": analyze(wav(bass))}
    mix = analyze(wav(x+bass))
    result = recheck_stems("lowend", [0., .5], mix, stems)
    assert result["bass_minus_kick_db"] == pytest.approx(-6.0206, abs=.001)
    bass[:8000] = 0
    stems["808"] = analyze(wav(bass))
    with pytest.raises(ValueError, match="808"):
        recheck_stems("lowend", [0., .5], mix, stems)
