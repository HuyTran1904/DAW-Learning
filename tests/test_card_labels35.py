"""Only public catalogue metadata, kept separate from the evaluation sets."""
from pathlib import Path

import pytest

from coach import knowledge as kb


@pytest.mark.parametrize("sid", [
    "live-midi-ornament", "live-midi-quantize", "live-midi-span", "live-midi-stacks",
    "live-midi-lfo", "live-midi-warp", "live-midi-arp",
])
def test_copying_a_study_card_returns_its_actual_chapter(tmp_path: Path, sid: str) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach

    row = next(r for r in kb.catalog() if r["id"] == sid)
    for label in (row["objective"], row["section"], kb.fold(row["objective"])):
        _, hits = kb.search(label, tmp_path)
        assert hits and hits[0]["id"] == sid
        result = coach(Question(question=label), root=tmp_path)
        assert result.sources and result.sources[0].id == sid + ":" + row["section"]
        assert not result.observations
    kb.remove(sid, tmp_path)
    assert not kb.search(row["objective"], tmp_path)[1]


def test_ambiguous_and_modified_labels_are_not_navigation() -> None:
    from coach.exercise_match import matching_label

    objective = "Thử đổi từ C♯ sang D trên lưới 3/4"
    rows = [dict(id=k, section="12.3.2 Seed", objective=objective, exercise={"question": "q"})
            for k in ("one", "two")]
    for label in (objective, "12.3.2 Seed"):
        assert matching_label(label, rows) is None
        assert matching_label(label, rows[:1]) == ("one", "12.3.2 Seed")
    for label in (objective + " trong file này", "đừng " + objective,
                  objective.replace("♯", ""), objective.replace("3/4", "4/4"),
                  objective + " 日本語", "Seed", "12.3.2"):
        assert matching_label(label, rows[:1]) is None


def test_label_does_not_bypass_product_or_timestamp_guards(tmp_path: Path) -> None:
    from coach.intent import parse
    q = next(r["objective"] for r in kb.catalog() if r["id"] == "ff-q-dynamic")
    assert not any(row["id"].startswith("ff-") for row in kb.search(q, tmp_path)[1])
    assert parse("12.2.6 Ornament").kind == "knowledge"
    assert parse("12.2.6 Ornament trong file này").clarify
    for malformed in ("12.2.6 giây", "giây 1,2,3", "tại 00:04.5.2s", "1,25.5 s"):
        assert parse(malformed).clarify and not parse(malformed).time
    assert parse("1,25 giây").time == (1.25,)


def test_product_goals_require_an_explicit_tool_before_opening(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach

    products = [r for r in kb.catalog() if r.get("product")]
    assert products
    for row in products:
        question = Question(question=row["objective"])
        reply = coach(question, root=tmp_path)
        assert reply.scope == "missing" and not reply.sources and not reply.observations
        assert not reply.clips and not reply.model_id
        assert reply.choices == [row["exercise"]["question"]]
        explicit = coach(Question(question=reply.choices[0]), root=tmp_path)
        assert explicit.sources[0].id == row["id"] + ":" + row["section"]
    kb.remove(products[0]["id"], tmp_path)
    assert not coach(Question(question=products[0]["objective"]), root=tmp_path).choices
