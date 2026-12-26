from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.main import create_app
from api.spectrum91 import measure_bands
from coach.audio import analyze
from tests.test_audio import RATE, wav


def test_window_and_peaks_match_full_resolution_analyzer() -> None:
    samples = np.zeros((RATE * 2, 2))
    samples[RATE:RATE + 260, 0] = 0.15
    data = wav(samples)
    quiet = measure_bands(data, 0, 1)
    assert all(b.percent is None and b.peak_hz is None for b in quiet.bands)
    result = measure_bands(data, .75, 1.25)
    ref = analyze(data, start=.75, duration=1.25)
    assert (result.start, result.duration, result.spacing) == (.75, 1.25, RATE / 4096)
    assert len(result.bands) == 7
    assert [b.percent for b in result.bands] == list(ref.bands.values())
    for b in result.bands:
        mask = (ref.frequencies >= b.low) & (ref.frequencies < b.high)
        assert b.peak_hz == ref.frequencies[mask][ref.power[mask].argmax()]


def test_spectrum_local_only(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path / "book"), base_url="http://127.0.0.1") as client:
        url = "/api/v1/self/spectrum"
        data = wav(np.zeros(RATE))
        assert client.post(url, content=data).status_code == 403
        client.headers["x-classroom"] = "1"
        for start, duration in [(0, .4), (-1, 1), (.51, .5), (0, 11), ("nan", .5)]:
            assert client.post(f"{url}?start={start}&duration={duration}", content=data).status_code == 422
        url += "?start=0.5&duration=0.5"
        assert client.post(url, content=b"bad").status_code == 422
        result = client.post(url, content=data)
        assert result.status_code == 200
        assert set(result.json()) == {"start", "duration", "spacing", "bands"}
    with pytest.raises(ValueError):
        measure_bands(data, 0, float("nan"))

def test_level_evidence_keeps_original_time_and_silence(tmp_path: Path) -> None:
    from coach.acoustics import db, interpolated_peak
    from api.spectrum91 import measure_levels

    samples = np.zeros((2*RATE, 2))
    samples[RATE+110:RATE+130,0] = .5
    data = wav(samples)
    silent = measure_levels(data, 0, 1)
    assert not silent.whole and not silent.rails
    assert (silent.rms_dbfs, silent.sample_dbfs, silent.crest_db, silent.lufs,
            silent.peak_time, silent.interpolated_dbfs) == (None,)*6
    part = measure_levels(data, 1, 1)
    ref = analyze(data, start=1, duration=1)
    assert part.start == part.duration == 1 and not part.whole
    assert part.peak_time == pytest.approx(1+110/RATE)
    assert part.lufs == ref.lufs
    assert part.sample_dbfs == db(ref.peak)
    assert part.interpolated_dbfs == db(interpolated_peak(ref.samples)[0])
    assert part.rms_dbfs is not None and part.sample_dbfs is not None
    assert part.crest_db == pytest.approx(part.sample_dbfs-part.rms_dbfs)
    with TestClient(create_app(tmp_path / "book"),base_url="http://127.0.0.1") as client:
        url = "/api/v1/self/levels?start=0&duration="
        assert client.post(url+"2",content=data).status_code==403
        client.headers["x-classroom"]="1"
        for seconds in ["nan","0.49","2.001","inf"]:
            assert client.post(url+seconds,content=data).status_code==422
        assert client.post(url+"1",content=b"not audio").status_code==422
        result = client.post(url+"2",content=data)
        assert result.status_code==200 and result.json()["whole"]
        assert result.json()["duration"] == 2
