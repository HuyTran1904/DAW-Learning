from io import BytesIO
from pathlib import Path
import json
import tomllib

import numpy as np
import pytest
import soundfile as sf
from coach.audio import analyze


def track(seconds: int, rate: int, subtype: str) -> bytes:
    out = BytesIO()
    with sf.SoundFile(out, "w", rate, 2, format="WAV", subtype=subtype) as audio:
        block = np.zeros((rate, 2))
        for index in range(seconds):
            block.fill(0)
            if index in (0, seconds//2, seconds-1):
                block[0, 0] = .25
                block[-1, 1] = -.75 if index == seconds-1 else -.25
            audio.write(block)
    return out.getvalue()


def test_full_120() -> None:
    report = analyze(track(120, 44100, "PCM_16"))
    assert report.peak_location == (120*44100-1, 1)
    assert report.rms == pytest.approx(np.sqrt((5*.25**2+.75**2)/(120*44100*2)))


def test_last_ten_seconds(tmp_path: Path) -> None:
    from coach.audio import inspect_audio, MAX_UPLOAD_MIB
    from coach.history import save, versions
    from coach.exports import recent_exports, read_export
    config = Path(__file__).resolve().parents[1]/".streamlit/config.toml"
    assert tomllib.loads(config.read_text())["server"]["maxUploadSize"] == MAX_UPLOAD_MIB
    (tmp_path/"song.wav").write_bytes(track(300, 48000, "PCM_24"))
    data = read_export(recent_exports(tmp_path, ["wav"])[0])
    assert inspect_audio(data).seconds == 300
    with pytest.raises(ValueError):
        analyze(data)
    report = analyze(data, start=290, duration=10)
    assert report.peak_location == (479999, 1)
    assert report.samples[-1, 1] == -.75
    db = tmp_path/"test.sqlite3"
    save(db, "song", "tail", report)
    metrics = json.loads(versions(db, "song")[0]["metrics"])
    assert metrics["Source start (s)"] == 290
    assert metrics["Source duration (s)"] == 300
    with pytest.raises(ValueError):
        analyze(data, start=291, duration=10)
    with pytest.raises(ValueError):
        inspect_audio(data[:-16])


@pytest.mark.parametrize("frame", [65535, 65536, 65537])
def test_block_boundary_and_polarity(frame: int) -> None:
    buf = BytesIO()
    samples = np.zeros((65539, 2))
    samples[frame] = [.625, -.625]
    sf.write(buf, samples, 44100, format="WAV", subtype="PCM_24")
    report = analyze(buf.getvalue())
    assert report.peak_location == (frame, 0)
    np.testing.assert_array_equal(report.samples, samples)
    assert report.rms == pytest.approx(.625/np.sqrt(len(samples)))


@pytest.mark.parametrize("fmt", ["FLAC", "MP3"])
def test_small_compressed_long_decode_rejected(fmt: str, monkeypatch: pytest.MonkeyPatch) -> None:
    if fmt not in sf.available_formats():
        pytest.skip("Codec unavailable")
    buf = BytesIO()
    with sf.SoundFile(buf, "w", 48000, 2, format=fmt) as output:
        block = np.zeros((48000, 2), dtype=np.float32)
        for _ in range(122):
            output.write(block)
    assert len(buf.getvalue()) < 2**22
    monkeypatch.setattr(sf.SoundFile, "read", lambda *args, **kw: pytest.fail("decoded before validation"))
    with pytest.raises(ValueError, match="WAV"):
        analyze(buf.getvalue())


def test_bounded_welch_matches_unbatched_scipy() -> None:
    from unittest.mock import patch
    from scipy.signal import welch
    import coach.audio as audio

    data = np.random.default_rng(123).normal(0, .08, (655370, 2))
    data[131072, 1] = -.95
    out = BytesIO()
    sf.write(out, data, 44100, format="WAV", subtype="DOUBLE")
    original = welch(data, fs=44100, axis=0, nperseg=4096, detrend=False, window="hann")
    with patch.object(audio, "welch", wraps=welch) as calls:
        measured = analyze(out.getvalue())
        assert max(len(call.args[0]) for call in calls.call_args_list) <= 262144
    np.testing.assert_allclose(measured.power, original[1].mean(axis=1), rtol=1e-12)
    np.testing.assert_array_equal(measured.frequencies, original[0])
