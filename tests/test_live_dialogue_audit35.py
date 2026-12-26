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


def test_review_separates_service_status_from_musical_limits(tmp_path: Path) -> None:
    from tools.review_dialogues35 import review_turn

    question = "Fruity Delay 3"
    result = coach(Question(question=question),root=tmp_path)
    known = {s.id: s for s in result.sources}
    result.limitations.append("Ollama chưa sẵn sàng.")
    entry = dict(question=question, answer=result.model_dump(), response="offline", ok=True)
    turn = review_turn(entry,question,known,result.index_version)
    assert turn["limits"] == result.limitations[:-1]
    assert turn["links"][0]["url"] == result.sources[0].url
    assert not {"mode","model_id","response","ok","expected"} & turn.keys()
    with pytest.raises(ValueError):
        review_turn(entry,"different question",known,result.index_version)
    with pytest.raises(ValueError):
        review_turn(entry,question,{},result.index_version)
    with pytest.raises(ValueError):
        review_turn(entry,question,known,"old index")


def test_sheet_counts_blanks_and_uncertainty_without_inferring_a_score() -> None:
    from coach.knowledge import digest
    from tools.review_dialogues35 import DIMENSIONS, summarize

    pack = [[{"question":"test"}]]
    row = dict.fromkeys(DIMENSIONS,"")
    row.update(note="private comment",teaching="unsure",genre="na")
    sheet = dict(id=digest(pack),answers=[row])
    report = summarize(pack,sheet)
    assert report["complete"] == 0 and report["revisit"] == [1]
    assert report["counts"]["teaching"]["unsure"] == 1
    assert report["counts"]["citation"]["unrated"] == 1
    assert report["counts"]["genre"]["pass"] == 0
    assert "private comment" not in str(report)
    with pytest.raises(ValueError):
        summarize([],sheet)
    row["citation"]="invalid"
    with pytest.raises(ValueError):
        summarize(pack,sheet)
