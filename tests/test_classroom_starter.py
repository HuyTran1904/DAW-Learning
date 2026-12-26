from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient

from api.main import create_app
from coach import first_session


def test_first_session_preserves_v1_and_detects_other_tab(tmp_path: Path) -> None:
    db = tmp_path / "trial.db"
    first_session.save_session(db, {"minutes": "30", "beat": "1", "other": "giữ"})
    client = TestClient(create_app(db), base_url="http://127.0.0.1", headers={"x-classroom": "1"})
    url = "/api/v1/starter"
    data = client.get(url).json()
    profile = data["profile"]
    assert profile["minutes"] == 30 and profile["checked"] == ["beat"]
    body = {"version": data["version"], "profile": profile}
    profile.update(target="bass_808", checked=["rack"], reflection="Nghe ở ô 1")
    assert client.put(url, json=body).status_code == 200
    assert client.put(url, json=body).status_code == 200
    profile["target"] = "pulse"
    assert client.put(url, json=body).status_code == 409
    profile["checked"] = ["minutes"]
    assert client.put(url, json=body).status_code == 422
    saved = first_session.load_session(db)
    assert (saved["beat"], saved["rack"], saved["target"], saved["other"]) == ("0", "1", "bass_808", "giữ")
    with ZipFile(BytesIO(client.get(url + "/project.zip").content)) as kit:
        for version in ("A", "B"):
            wav = client.get(f"{url}/{version}.wav").content
            assert wav == kit.read(f"Reference/{version}.wav")
