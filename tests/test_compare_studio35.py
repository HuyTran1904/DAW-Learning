from pathlib import Path
import os

import pytest

from tools import compare_studio as probe


def test_memory_is_a_process_measurement() -> None:
    peak=probe.peak_memory_mib()
    if probe.sys.platform in {"win32","linux","darwin"}:
        assert peak is not None and peak>0


def test_serving_path_uses_real_selection_and_restores_config(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DAW_RETRIEVAL","fts")
    monkeypatch.delenv("DAW_MINILM",raising=False)
    def search(query: str,root: Path) -> tuple[str,list[dict]]:
        assert os.environ["DAW_RETRIEVAL"]=="rerank"
        assert os.environ["DAW_MINILM"]==str(tmp_path)
        return "snapshot",[{"id":"a"}]
    monkeypatch.setattr(probe.hybrid,"search",search)
    records=[{"query":"EQ","predictions":{"fts":["a"]}}]
    result=probe.evaluate_serving_path(records,"snapshot",tmp_path)
    assert records[0]["predictions"]["serving"]==["a"]
    assert result["p95_ms"]==result["median_ms"] and result["cpu_seconds"]>=0
    with pytest.raises(ValueError,match="generation changed"):
        probe.evaluate_serving_path(records,"old",tmp_path)
    assert os.environ["DAW_RETRIEVAL"]=="fts" and "DAW_MINILM" not in os.environ
