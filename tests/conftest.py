"""Local Streamlit entry point for tests that exercise file upload."""
from pathlib import Path
from http.client import HTTPConnection
from shutil import copyfile

import pytest


@pytest.fixture
def isolated_app(tmp_path: Path) -> str:
    source = Path(__file__).resolve().parents[1]/"app.py"
    return str(copyfile(source, tmp_path/"app.py"))

@pytest.fixture(autouse=True)
def offline_ollama(monkeypatch: pytest.MonkeyPatch) -> None:
    """A Python-only CUDA mask cannot stop a separate Ollama server loading a GPU."""
    connect=HTTPConnection.connect
    def guarded(client: HTTPConnection) -> None:
        if client.port==11434 and client.host in ("127.0.0.1","localhost","::1"):
            if getattr(client,"_method","")=="POST":
                pytest.fail("Unexpected local inference in unit tests. Inject the provider or use a live probe.")
            raise ConnectionRefusedError("Ollama discovery is offline in tests")
        connect(client)
    monkeypatch.setattr(HTTPConnection,"connect",guarded)
