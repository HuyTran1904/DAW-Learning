from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from tools.conversations35 import cases
from tools.teacher_dialogues35 import assess


def test_frozen_dialogues_read_only() -> None:
    assert len(cases()) == 50
    assert all(row.get("first") and row.get("followup") for row in cases())


def test_no_credit_for_fallback_as_model_or_mismatched_evidence(tmp_path: Path) -> None:
    result = coach(Question(question="Fruity Delay 3"), root=tmp_path)
    known = {s.id: s for s in result.sources}
    version = result.index_version
    row = assess(result,"fl-delay3",known,version)
    assert row["ok"] and row["response"] == "offline" and "clips" not in row["answer"]
    assert not assess(result,"fl-delay3",known,"different")["ok"]
    assert not assess(result,"fl-verb2",known,version)["ok"]
    assert not assess(result,"fl-delay3",{},version)["ok"]
    result.claims[0].evidence = ["missing"]
    assert not assess(result,"fl-delay3",known,version)["ok"]


def test_clarification_requires_real_request_for_input(tmp_path: Path) -> None:
    result = coach(Question(question="Nghe mono giây 4"), root=tmp_path)
    row = assess(result, "-", {}, "")
    assert row["ok"] and row["response"] == "clarification"
    result.missing_inputs.clear()
    assert not assess(result, "-", {}, "")["ok"]
