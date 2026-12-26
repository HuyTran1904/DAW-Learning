from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import create_app
from api.selfstudy import read_blind
from coach.abx_history import Session


@pytest.mark.parametrize("match", ["", "0", "1"])
def test_selected_export_only(match: str, tmp_path: Path) -> None:
    trial = Session("a"*32, "side" if match else "", match, (1, 1.5, 4, -2 if match=="1" else 0, 0),
                    tuple(zip("AAABBABB", "ABABABAB")))
    with TestClient(create_app(tmp_path/"book"), base_url="http://127.0.0.1") as client:
        url = "/api/v1/self/blind"
        data = trial.export().encode()
        assert client.post(url, content=data).status_code == 403
        client.headers["x-classroom"] = "1"
        r = client.post(url, content=data)
        assert r.status_code == 200
        body = r.json()
        assert body["matched"] == {"":None, "0":False, "1":True}[match]
        assert body["score"] == trial.score == 4
        assert body["choices"] == "ABABABAB" and body["targets"] == "AAABBABB"
        assert body["start_a"] == 1 and body["start_b"] == 1.5 and body["seconds"] == 4
        assert client.get("/api/v1/abx").json() == []
        for bad in (data.replace(b"1,A,A,1", b"1,A,A,0"), data[:35], b"x"*8193):
            assert client.post(url, content=bad).status_code == 422
        assert client.get("/api/v1/abx").json() == []


def test_blank_csv_not_evidence() -> None:
    with pytest.raises(ValueError):
        read_blind(b"")
