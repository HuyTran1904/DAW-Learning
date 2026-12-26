from pathlib import Path
import os

import pytest

pytest.importorskip("fastapi")
from tools import serving_probe35 as probe


def test_rank_diagnosis_distinguishes_missing_candidates_from_order() -> None:
    result = probe.candidate_diagnosis([1, 2, 5, 0, 0], [1, 1, 4, 0, 0], 1)
    assert result == dict(first=1, lower_in_five=2, absent_with_hits=1,
                          empty=1, improved=2, worsened=0)
    with pytest.raises(ValueError):
        probe.candidate_diagnosis([0], [1], 0)
    with pytest.raises(ValueError):
        probe.candidate_diagnosis([1], [1], 1)


def test_guarded_ranking_uses_the_live_route_without_writing_questions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = [{"id": str(n), "section": "test"} for n in range(6)]
    monkeypatch.setattr(probe.hybrid, "minilm", lambda path: None)
    monkeypatch.setenv("DAW_RETRIEVAL", "fts")
    def compare(*args, **kwargs):
        assert os.environ["DAW_RETRIEVAL"] == "rerank"
        return "v", {"fts": rows[:2], "dense": [*rows[2:5], rows[1], rows[0]],
                     "hybrid": rows[1:], "rerank": [rows[5], rows[1], rows[0]]}
    monkeypatch.setattr(probe.hybrid, "compare", compare)
    cases = [{"question": "private example", "expected": "1"}]
    result = probe.measure(cases, "v", tmp_path, tmp_path)
    assert "private example" not in str(result)
    assert result["candidates"]["lower_in_five"] == result["candidates"]["improved"] == 1
    assert result["scores"]["fts"]["mrr5"] == .5
    assert result["scores"]["rerank"]["hit1"] == 0
    assert result["scores"]["serving"]["hit1"] == 1
    assert result["scores"]["dense"]["hit3"] == 0
    assert result["truncated_queries"] == result["omitted_chapters"] == 0
    assert os.environ["DAW_RETRIEVAL"] == "fts"
    with pytest.raises(ValueError, match="generation"):
        probe.measure(cases, "other", tmp_path, tmp_path)


def test_fallback_cannot_count_as_model_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(probe.hybrid, "minilm", lambda path: None)
    def broken(*args, **kwargs):
        raise RuntimeError("encoder unavailable")
    monkeypatch.setattr(probe.hybrid, "compare", broken)
    monkeypatch.setattr(probe.kb, "search", lambda *args, **kwargs: ("v", []))
    with pytest.raises(RuntimeError, match="fallback"):
        probe.measure([{"question": "test", "expected": "1"}], "v", tmp_path, tmp_path)
    assert probe.hybrid.compare is broken

def test_skipped_rerank_still_has_an_independent_dense_measurement(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    model = object()
    row = dict(id="open", section="only")
    def compare(text, root, encoder, *args, **kwargs):
        dense = [row] if encoder is model else []
        return "v", dict(fts=[row], dense=dense, hybrid=dense, rerank=dense)
    monkeypatch.setattr(probe.hybrid, "compare", compare)
    monkeypatch.setattr(probe.hybrid, "minilm", lambda folder: model)
    report = probe.measure([dict(question="open example", expected="open")], "v", tmp_path, tmp_path)
    assert report["fast_paths"] == 1
    assert report["scores"]["dense"]["hit1"] == report["scores"]["serving"]["hit1"] == 1
