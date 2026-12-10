from io import BytesIO
import numpy as np
import pytest
import soundfile as sf

from coach.audio import analyze
from coach.acoustics import acoustic_metrics, loudness_curve, stereo
from coach.musical_analysis import pitch_contour, score_melody, transients
from coach.time_views import spectrogram
from coach.ab_player import loop_html


def recording(x, rate=16000, fmt="WAV"):
    buf = BytesIO()
    sf.write(buf, x, rate, format=fmt, subtype="PCM_24")
    return analyze(buf.getvalue())


def test_flac_stereo_and_loudness():
    t = np.arange(64000)/16000
    tone = .4*np.sin(2*np.pi*1000*t)
    r = recording(np.column_stack((tone,-tone)), fmt="FLAC")
    assert r.mime_type == "audio/flac"
    m = acoustic_metrics(r)
    assert m["Phase correlation"] == pytest.approx(-1)
    assert m["Side energy (%)"] == pytest.approx(100)
    assert m["Crest factor (dB)"] == pytest.approx(3.01, abs=.01)
    assert m["Spectral centroid (Hz)"] == pytest.approx(1000, abs=1)
    assert m["Interpolated peak (dBFS, 4×)"] >= 20*np.log10(r.peak)-.02
    for width in (.4,3):
        _, levels = loudness_curve(r,width)
        assert levels[-1] == pytest.approx(r.lufs, abs=.05)
    data = spectrogram(r,0,4,8000,mel=True)
    assert np.isfinite(data["level"]).all() and len(data["level"]) > 48
    assert "createBufferSource" in loop_html(r,r,.5,(-3.,0.))
    with pytest.raises(ValueError):
        loop_html(r,r,4.,(0,0))


def test_pitch_reference_and_rhythm():
    t = np.arange(64000)/16000
    freq = np.where(t<2,440,440*2**(1/12))
    r = recording(.2*np.sin(2*np.pi*np.cumsum(freq)/16000))
    notes = score_melody(pitch_contour(r), "start_s,end_s,midi\n0,2,69\n2,4,70\n5,6,71")
    assert all(abs(n["median_cents"]) < 5 and n["within_50_cents_pct"] > 95 for n in notes[:2])
    assert notes[-1]["median_cents"] is None
    clicks = recording(np.where(t % .5 < .04, .5*np.sin(2*np.pi*1000*t), 0))
    times,bpm = transients(clicks)
    assert bpm == pytest.approx(120, abs=2)
    assert len(times) == 8
    silent = recording(np.zeros(16000))
    assert pitch_contour(silent) == [] and transients(silent)[1] is None and stereo(silent) == {}
    assert acoustic_metrics(silent)["Quiet duration (s, RMS < −60 dBFS)"] == 1
