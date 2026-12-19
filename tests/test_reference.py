from io import BytesIO
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.reference import matching_gains, preview, spectrum_pair
from coach.time_views import spectrogram, waveform


def tone(gain: float, rate: int = 48000) -> bytes:
    buf = BytesIO()
    sf.write(buf, gain * np.sin(2*np.pi*1000*np.arange(rate)/rate), rate, format="WAV", subtype="FLOAT")
    return buf.getvalue()


def test_matched_previews_and_spectrum():
    a, b = analyze(tone(1.2)), analyze(tone(2.4))
    ga, gb = matching_gains(a, b)
    x, y = analyze(preview(a, ga)), analyze(preview(b, gb))
    assert x.peak == pytest.approx(10**(-1/20), abs=1e-6)
    assert x.lufs == pytest.approx(y.lufs, abs=.01)
    hz, left, right = spectrum_pair(a, b, (ga, gb))
    np.testing.assert_allclose(left, right, atol=1e-6)
    low_rate = analyze(tone(.2, 32000))
    assert spectrum_pair(a, low_rate, (0, 0))[0][-1] == 16000
    assert matching_gains(a, analyze(tone(0))) is None


def test_reference_page(isolated_app: str):
    app = AppTest.from_file(isolated_app, default_timeout=20).run()
    with patch("streamlit.file_uploader", side_effect=[BytesIO(tone(.2)), BytesIO(tone(.4))]):
        app.radio[0].set_value("So sánh tham chiếu").run()
    assert not app.exception and len(app.get("audio")) == 2
    assert app.checkbox[0].value and len(app.dataframe[0].value) == 7
    assert len(app.get("arrow_vega_lite_chart")) >= 4
    with patch("streamlit.file_uploader", side_effect=[BytesIO(tone(.2)), BytesIO(tone(.4))]):
        app.checkbox[0].uncheck().run()
    assert not app.checkbox[0].value and not app.exception


def test_time_views_preserve_transitions_gain_and_shorter_duration():
    rate = 16000
    t = np.arange(rate // 2) / rate
    signal = np.concatenate([np.sin(2*np.pi*f*t) for f in (1000, 4000)])
    buffer = BytesIO()
    sf.write(buffer, np.column_stack((signal, -signal)), rate, format="WAV", subtype="FLOAT")
    report = analyze(buffer.getvalue())
    envelope = waveform(report, -6, duration=2)
    assert envelope["high"].max() == pytest.approx(10**(-6/20))
    assert envelope["low"].min() == pytest.approx(-10**(-6/20))
    assert envelope["end"][-1] == 1
    grid = spectrogram(report, 0, duration=2, upper_hz=8000)
    quieter = spectrogram(report, -6, duration=2, upper_hz=8000)
    for start, frequency in ((0, 1000), (0.64, 4000)):
        indices = np.flatnonzero(np.isclose(grid["start"], start))
        index = indices[np.argmax(grid["level"][indices])]
        assert grid["low"][index] <= frequency <= grid["high"][index]
        assert quieter["level"][index] == pytest.approx(grid["level"][index] - 6)
    assert grid["end"].max() == 1
