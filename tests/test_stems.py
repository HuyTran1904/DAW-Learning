from io import BytesIO
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.stems import listening_checks, summarize, timed_checks


def recording(name: str, frequency: int, amplitude: float = 0.25) -> BytesIO:
    data = BytesIO()
    signal = amplitude * np.sin(2*np.pi*frequency*np.arange(48000)/48000)
    sf.write(data, signal, 48000, format="WAV", subtype="FLOAT")
    data.name = name
    data.size = len(data.getvalue())
    return data


def test_overlap_and_relative_levels():
    files = [recording("bass", 100), recording("keys", 150, .5),
             recording("vocal", 1000), recording("silent", 0)]
    stems = [summarize(f.name, analyze(f.getvalue())) for f in files]
    assert stems[1].rms_dbfs - stems[0].rms_dbfs == pytest.approx(6.0206)
    check, = listening_checks(stems)
    assert (check.first, check.second, check.band) == ("bass", "keys", "60–250 Hz")
    assert min(check.first_share, check.second_share) > 99


def test_stems_screen(isolated_app: str):
    app = AppTest.from_file(isolated_app, default_timeout=20).run()
    files = [recording("bass.wav", 100), recording("keys.wav", 150)]
    with patch("streamlit.file_uploader", return_value=files):
        app.radio[0].set_value("Phân tích stem").run()
    assert not app.exception and not app.error
    assert list(app.dataframe[0].value["Stem"]) == ["1. bass.wav", "2. keys.wav"]
    assert any("60–250 Hz" in message.value for message in app.markdown)
    assert any("0.00–1.00 s" in message.value for message in app.markdown)


def test_low_end_rubric_excludes_shared_high_band() -> None:
    stems = [summarize(name, analyze(recording(name, 2500).getvalue())) for name in ("kick","808")]
    assert timed_checks(stems)
    assert not timed_checks(stems,max_band_hz=250)


def test_local_overlap_uses_common_time_and_activity():
    def gated(name, rate, start, end, duration, gain=.25):
        t = np.arange(int(rate * duration)) / rate
        signal = gain * np.sin(2*np.pi*100*t) * ((t >= start) & (t < end))
        buf = BytesIO()
        sf.write(buf, np.column_stack((signal, -signal)), rate, format="WAV", subtype="FLOAT")
        return summarize(name, analyze(buf.getvalue()))

    a = gated("a", 44100, .25, 1.5, 2)
    b = gated("b", 22050, .75, 2, 1.6)
    c = gated("c", 48000, 1.5, 2, 2)
    quiet = gated("quiet", 48000, .25, 2, 2, gain=.0001)
    hit, = timed_checks([a, b])
    assert (hit.start, hit.end, hit.band) == (.75, 1.5, "60–250 Hz")
    assert listening_checks([a, c]) and not timed_checks([a, c])
    assert not timed_checks([a, quiet])
    assert not timed_checks([a, gated("short", 8000, 0, 1, .1)])
