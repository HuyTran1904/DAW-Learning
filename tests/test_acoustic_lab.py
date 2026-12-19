from io import BytesIO
import numpy as np
import pytest
import soundfile as sf

from coach.audio import analyze
from coach.acoustics import acoustic_metrics, loudness_curve, stereo
from coach.musical_analysis import pitch_contour, score_melody, transients
from coach.time_views import spectrogram
from coach.ab_player import loop_html
from coach.grading import master_metrics


def recording(x, rate=16000, fmt="WAV"):
    buf = BytesIO()
    sf.write(buf, x, rate, format=fmt, subtype="PCM_24")
    return analyze(buf.getvalue())


def test_master_peak_across_block_boundary_and_silence() -> None:
    x = np.zeros((70000,2))
    x[65536,1] = .75
    x[65535,0] = .5
    metrics = master_metrics(recording(x))
    assert metrics["peak_channel"] == 2
    assert metrics["peak_4x_s"] == 65536/16000
    assert metrics["peak_4x_dbfs"] == pytest.approx(20*np.log10(.75), abs=.01)
    assert all(value is None for value in master_metrics(recording(np.zeros(16000))).values())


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


@pytest.mark.parametrize("bad_row", [
    "1,2", "1,2,69,70", "x,2,69", "1,,69", "1,2,69.5", "1,2,128",
    "nan,2,69", "1,inf,69", "1,1,69", "0.5,2,69", '1,2,"69', '1,2,"69"x',
])
def test_reference_csv_reports_bad_line(bad_row):
    with pytest.raises(ValueError, match="Dòng 3"):
        score_melody([], f"start_s,end_s,midi\n0,1,69\n{bad_row}")


def test_reference_csv_accepts_spreadsheet_bom_and_blank_lines():
    result = score_melody([], '\ufeffstart_s,end_s,midi\r\n\r\n"0","1","69"')
    assert len(result) == 1 and result[0]["voiced_frames"] == 0


def test_pitch_ui_recovers_after_invalid_csv(tmp_path):
    from pathlib import Path
    from shutil import copyfile
    from unittest.mock import patch
    from streamlit.testing.v1 import AppTest

    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    buf = BytesIO()
    sf.write(buf, .2 * np.sin(2 * np.pi * 440 * np.arange(16000) / 16000), 16000, format="WAV")
    with patch("streamlit.file_uploader", return_value=buf):
        app = AppTest.from_file(str(entry), default_timeout=30).run()
        app.button(key="studio-page-Audio Analyzer").click().run(timeout=30)
        next(x for x in app.selectbox if x.label == "Chọn phép đo").set_value("Cao độ đơn âm").run()
        next(w for w in app.text_area if "Giai điệu tham chiếu" in w.label).set_value('start_s,end_s,midi\n0,1,"69').run()
        assert not app.exception and "Dòng 2" in app.error[0].value
        next(w for w in app.text_area if "Giai điệu tham chiếu" in w.label).set_value("start_s,end_s,midi\n0,1,69").run()
        assert not app.exception and not app.error
        assert app.dataframe[-1].value["within_50_cents_pct"][0] == 100
