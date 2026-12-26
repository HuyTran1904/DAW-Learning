from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api import coaching
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.mark.parametrize("level", ["new", "deep"])
def test_offline_explanation_and_check_trace_back_to_the_exercise(tmp_path: Path, level: str) -> None:
    answer = coach(Question(question="ôn kiến thức", previous="ref-fl-peak", level=level), root=tmp_path)
    assert answer.explanation and answer.verify and answer.practice
    claims = {(c.kind, c.text) for c in answer.claims if c.evidence == [answer.sources[0].id]}
    assert ("explanation", answer.explanation) in claims
    assert ("verification", answer.verify) in claims
    assert not any(c.kind == "observed" for c in answer.claims)


@pytest.mark.parametrize("field", ["beginner", "technical", "exercise"])
def test_changed_lesson_body_with_identical_link_cannot_be_served(
    tmp_path: Path, field: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = coaching.illustrate_pitch
    rows = kb.catalog()
    def change_during_render(question: Question, result: coaching.Advice) -> None:
        original(question, result)
        assert result.sources[0].id.startswith("fl-peak:")
        updated = []
        for row in rows:
            if row["id"] == "fl-peak":
                value = dict(row["exercise"], check="changed") if field == "exercise" else "changed"
                row = {**row, field: value}
            updated.append(row)
        monkeypatch.setattr(kb, "catalog", lambda: updated)

    monkeypatch.setattr(coaching, "illustrate_pitch", change_during_render)
    answer = coach(Question(question="ôn kiến thức", previous="ref-fl-peak"), root=tmp_path)
    assert answer.scope == "missing" and not answer.sources and not answer.practice
    assert not answer.clips and not answer.observations
