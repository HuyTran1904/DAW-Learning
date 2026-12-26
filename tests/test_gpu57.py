from pathlib import Path
import pytest

from tools import gpu57
from coach.runtime40 import MODELS


def test_refuse_shared_or_tight_gpu(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DAW_GPU_BENCHMARK","1")
    monkeypatch.setattr(gpu57.LocalOllama,"_request",lambda *a: {"models":[{"name":MODELS[1]}]})
    with pytest.raises(RuntimeError,match="Ollama"):
        with gpu57.guarded(MODELS[1]):
            pytest.fail("must not touch a pre-existing runner")
    monkeypatch.setattr(gpu57.LocalOllama,"_request",lambda *a: {"models":[]})
    monkeypatch.setattr(gpu57,"read_gpu",lambda:gpu57.Reading(6200,1600,55,9))
    with pytest.raises(RuntimeError,match="VRAM"):
        with gpu57.guarded(MODELS[2]):
            pytest.fail("8B cannot maintain reserve")
    for free,temp in [(1791,45),(3000,78)]:
        with pytest.raises(RuntimeError):
            gpu57.check(gpu57.Reading(free,4100,temp,50))


def test_stop_on_pressure(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DAW_GPU_BENCHMARK","1")
    monkeypatch.setenv("DAW_RUN",str(tmp_path))
    readings=iter([gpu57.Reading(6200,1600,55,9),gpu57.Reading(1500,6500,60,80)])
    monkeypatch.setattr(gpu57,"read_gpu",lambda:next(readings))
    monkeypatch.setattr(gpu57.LocalOllama,"_request",lambda *a: {"models":[]})
    with pytest.raises(RuntimeError,match="interrupted"):
        with gpu57.guarded(MODELS[1]) as client:
            assert client._cancelled.wait(3)


def test_cleanup_after_error(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DAW_GPU_BENCHMARK","1")
    monkeypatch.setenv("DAW_RUN",str(tmp_path))
    monkeypatch.setattr(gpu57,"read_gpu",lambda:gpu57.Reading(6200,1600,55,9))
    active=[]
    def request(self,path: str,body: dict|None=None) -> dict:
        if path=="/api/generate":
            assert body and body["model"]==MODELS[1] and body["keep_alive"]==0
            active.clear()
        return {"models":active}
    monkeypatch.setattr(gpu57.LocalOllama,"_request",request)
    with pytest.raises(ValueError,match="test"):
        with gpu57.guarded(MODELS[1]) as client:
            client.started=True
            active.append({"name":MODELS[1]})
            raise ValueError("test")
    assert not active
