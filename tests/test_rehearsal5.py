import json
from pathlib import Path
import pytest

from tools import rehearsal5 as rehearsal


def test_rehearsal_is_disposable(monkeypatch: pytest.MonkeyPatch,tmp_path: Path) -> None:
    meta=rehearsal.config("cpu")
    assert meta["fixture"] and not meta["deployable"]
    assert meta["base"].startswith("fixture/")
    assert meta["steps"]>=10
    monkeypatch.delenv("DAW_GPU_REHEARSAL",raising=False)
    with pytest.raises(PermissionError):
        rehearsal.guard("cuda")
    with pytest.raises(ValueError,match="namespace"):
        rehearsal.worker(tmp_path,"cpu","resume")
    monkeypatch.setattr(rehearsal,"ROOT",tmp_path)
    folder=tmp_path/"run"
    folder.mkdir()
    rehearsal.write(folder/"manifest.json",dict(meta,base="foreign"))
    with pytest.raises(ValueError,match="configuration"):
        rehearsal.worker(folder,"cpu","resume")
    with pytest.raises(FileExistsError):
        rehearsal.write(folder/"manifest.json",meta)
    assert json.loads((folder/"manifest.json").read_bytes())["base"]=="foreign"


def test_low_disk_stops_before_train(monkeypatch: pytest.MonkeyPatch,tmp_path: Path) -> None:
    from types import SimpleNamespace
    monkeypatch.setattr(rehearsal,"ROOT",tmp_path)
    folder=tmp_path/"run"
    folder.mkdir()
    rehearsal.write(folder/"manifest.json",rehearsal.config("cpu"))
    monkeypatch.setattr(rehearsal.shutil,"disk_usage",lambda _:SimpleNamespace(free=0))
    with pytest.raises(OSError,match="disk"):
        rehearsal.worker(folder,"cpu","stop")
