"""SMF diagnostics using isolated controller and key events, never rendered."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.key_measure import measure_keys
from api.main import create_app
from tests.test_midi_reference import song, TEMPO

# Existing CC64 boundary fixture in test_keyboard_touch, with a private track label.
CONTROL = bytes.fromhex("00 ff 03 03 78 79 7a 00 b0 40 40 00 90 45 50 83 60 90 45 00 00 b1 40 00 83 60 b0 40 3f")
PRESS = bytes.fromhex("00 90 45 50")
RELEASE = bytes.fromhex("01 80 45 00")


def test_tempo_and_pedal_are_local_to_the_correct_voice() -> None:
    report = measure_keys(song(TEMPO, CONTROL, TEMPO + PRESS + RELEASE))
    a, b = report.rows
    assert report.ppq == 480 and report.tempo_changes == 2
    assert (a.track, a.channel, a.start_ms, a.velocity) == (2, 1, 0, 80)
    assert (a.hold_ms, a.sustain_ms, a.default_tempo) == (500, 1000, True)
    assert b.bpm == 60 and not b.default_tempo and b.start_ms == 500
    assert b.sustain_ms is None and "CC64" in b.issue
    assert "xyz" not in report.model_dump_json()


def test_incomplete_data_is_not_measured_as_zero() -> None:
    assert measure_keys(song(PRESS)).rows[0].hold_ms is None
    overlap = measure_keys(song(PRESS + PRESS + RELEASE + RELEASE))
    assert all(r.hold_ms is None and "chồng" in r.issue for r in overlap.rows)
    down = bytes.fromhex("00 b0 40 40")
    up = bytes.fromhex("00 b0 40 3f")
    assert measure_keys(song(down + PRESS + RELEASE)).rows[0].sustain_ms is None
    assert measure_keys(song(up + PRESS + RELEASE)).rows[0].sustain_ms == 0
    assert measure_keys(song(PRESS + RELEASE, division=96)).ppq == 96


@pytest.mark.parametrize("data", [b"bad", song(RELEASE), song(PRESS, kind=2),
                                  song(PRESS, division=0), song(PRESS * 257)])
def test_refuse_unusable_midi(data: bytes) -> None:
    with pytest.raises(ValueError):
        measure_keys(data)


def test_local_keys_api(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path/"book"), base_url="http://127.0.0.1") as client:
        url = "/api/v1/self/keys"
        headers = {"x-classroom":"1"}
        assert client.post(url, content=CONTROL).status_code == 403
        assert client.post(url, headers=headers, content=CONTROL).status_code == 422
        assert client.post(url, headers=headers, content=b"x"*(512*1024+1)).status_code == 413
        res = client.post(url, headers=headers, content=song(TEMPO,CONTROL))
        assert res.status_code == 200 and res.json()["rows"][0]["sustain_ms"] == 1000
        assert res.headers["cache-control"] == "no-store"
