from io import BytesIO
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.audio import analyze, supports_mp3
from coach.feedback import INSUFFICIENT_EVIDENCE, level_check, loudness_note

RATE = 48000


def wav(samples, subtype="FLOAT"):
    buffer = BytesIO()
    sf.write(buffer, samples, RATE, format="WAV", subtype=subtype)
    return buffer.getvalue()


@pytest.mark.parametrize("frequency", [440, 1000])
@pytest.mark.parametrize("gain", [0.1, 0.5])
def test_tone(frequency, gain):
    tone = gain * np.sin(2*np.pi*frequency*np.arange(RATE)/RATE)
    report = analyze(wav(tone))
    assert report.peak == pytest.approx(gain)
    assert report.rms == pytest.approx(gain/np.sqrt(2))
    assert abs(report.frequencies[report.power.argmax()] - frequency) < RATE/4096
    if frequency == 1000:
        assert report.lufs == pytest.approx(20*np.log10(gain)-3.05, abs=0.15)
        assert report.bands["500–2000 Hz"] > 99
    stereo = analyze(wav(np.column_stack((tone, -tone))))
    assert stereo.lufs - report.lufs == pytest.approx(3.01, abs=.02)
    np.testing.assert_allclose(stereo.power, report.power)


def test_pcm_rails_and_feedback():
    result = analyze(wav(np.array([-1., 1., .5]), "PCM_16"))
    assert result.rail_hits == 2
    check = level_check(result)
    assert "2 mẫu" in check.evidence
    assert "không xác định méo" in check.limitation
    assert "FL Studio" in check.action
    assert result.lufs is None
    assert "0,4 giây" in loudness_note(result)


def test_silence_and_offset():
    silent = analyze(wav(np.zeros(RATE)))
    assert silent.rms == silent.peak == 0
    assert silent.lufs is None and all(x is None for x in silent.bands.values())
    assert level_check(silent).title == INSUFFICIENT_EVIDENCE
    assert "Tệp im lặng" in loudness_note(silent)
    dc = analyze(wav(np.full(RATE, .25)))
    assert dc.rms == dc.peak == .25
    assert dc.frequencies[dc.power.argmax()] == 0


def test_corrupted():
    with pytest.raises(ValueError):
        analyze(b"not audio")


@pytest.mark.skipif(not supports_mp3(), reason="MP3 codec unavailable")
def test_mp3_upload_and_measurements(isolated_app: str):
    encoded = BytesIO()
    tone = 0.25 * np.sin(2*np.pi*440*np.arange(RATE)/RATE)
    sf.write(encoded, tone, RATE, format="MP3")
    report = analyze(encoded.getvalue())
    assert report.mime_type == "audio/mpeg"
    assert report.subtype == "MPEG_LAYER_III"
    assert report.samples.shape == (RATE, 1)
    assert abs(report.frequencies[report.power.argmax()] - 440) < RATE/4096
    assert report.lufs is not None and "MP3 sau giải mã" in level_check(report).evidence
    with patch("streamlit.file_uploader", return_value=encoded) as uploader:
        app = AppTest.from_file(isolated_app).run(timeout=30)
        app.button(key="studio-page-Audio Analyzer").click().run(timeout=30)
    assert "mp3" in uploader.call_args.kwargs["type"]
    assert not app.exception and not app.error and len(app.get("audio")) == 1


def test_wav_only_uploader_without_mp3_codec(isolated_app: str):
    with patch("coach.audio.supports_mp3", return_value=False), patch("streamlit.file_uploader", return_value=None) as uploader:
        app = AppTest.from_file(isolated_app, default_timeout=20).run()
        app.button(key="studio-page-Audio Analyzer").click().run(timeout=30)
    assert not app.exception
    assert uploader.call_args.kwargs["type"] == ["wav", "flac"]


def test_uploaded_wav_renders(isolated_app: str):
    data = BytesIO(wav(np.sin(np.arange(RATE)*0.2)*0.2))
    with patch("streamlit.file_uploader", return_value=data):
        app = AppTest.from_file(isolated_app).run(timeout=30)
        app.button(key="studio-page-Audio Analyzer").click().run(timeout=30)
    assert not app.exception and not app.error
    assert len(app.metric) == 4
    assert len(app.get("audio")) == 1
    assert len(app.table) == 1
    assert {"Số đo", "Ước lượng phổ tần số", "Gợi ý cần nghe lại"} <= {item.value for item in app.subheader}
    assert any("Fruity Balance" in item.value for item in app.markdown)


def test_silent_upload_withholds_loudness_and_explains_next_check(isolated_app: str):
    with patch("streamlit.file_uploader", return_value=BytesIO(wav(np.zeros(RATE)))):
        app = AppTest.from_file(isolated_app).run(timeout=30)
        app.button(key="studio-page-Audio Analyzer").click().run(timeout=30)
    assert not app.exception and not app.error
    assert app.metric[2].value == "Chưa đo được"
    content = [item.value for item in app.markdown]
    assert any(INSUFFICIENT_EVIDENCE in item for item in content)
    assert any("Kiểm tra mute và vùng chọn" in item for item in content)


@pytest.mark.parametrize("repair_outer_size", [False, True])
def test_truncated_pcm_rejected_even_when_decoder_can_read_prefix(repair_outer_size):
    data = bytearray(wav(np.ones(4800), "PCM_16")[:-96])
    if repair_outer_size:
        data[4:8] = (len(data) - 8).to_bytes(4, "little")
    with pytest.raises(ValueError, match="WAV"):
        analyze(bytes(data))


def test_extreme_float64_rejected_before_dsp_overflows():
    with np.errstate(over="raise", invalid="raise"):
        with pytest.raises(ValueError):
            analyze(wav(np.array([1e200, -1e200]), "DOUBLE"))


def test_float_headroom_is_preserved():
    report = analyze(wav(np.array([-2., 0., 1.5]), "DOUBLE"))
    assert report.peak == 2.
    assert report.rail_hits == 2
