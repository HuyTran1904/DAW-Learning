from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient
from api.coaching import Question, coach
from api.main import create_app
from coach import knowledge as kb
from coach.review import teaching_fields_present


def test_study_list_and_first_citation_agree_even_for_shared_pages(tmp_path: Path) -> None:
    from api.study_catalog import study_cards

    expected = {kb.reference(r["id"], r["section"]): r for r in kb.catalog()
                if teaching_fields_present(r)}
    cards = study_cards(tmp_path)
    assert len(cards) == len(expected)
    assert {card.topic for card in cards} == set(expected)
    assert len({card.group for card in cards}) == 12
    for card in cards:
        row = expected[card.topic]
        assert card.objective == row["objective"]
        assert card.prompt == row["exercise"]["question"]
        assert card.publisher == row["publisher"]
        answer = coach(Question(question="ôn kiến thức", previous=card.topic), root=tmp_path)
        assert answer.sources[0].id == row["id"] + ":" + row["section"]
        assert answer.practice and answer.topic == card.topic
        linked = {(c.kind, c.text) for c in answer.claims if c.evidence == [answer.sources[0].id]}
        assert answer.explanation and ("explanation", answer.explanation) in linked
        assert answer.verify and ("verification", answer.verify) in linked


def test_stale_selection_cannot_replay_a_withdrawn_source(tmp_path: Path) -> None:
    from api.study_catalog import study_cards

    before = study_cards(tmp_path)
    card = next(c for c in before if c.topic == "ref-fl-score-log")
    kb.remove("fl-score-log", tmp_path)
    kb.rollback(tmp_path)
    assert card not in study_cards(tmp_path)
    result = coach(Question(question="ôn kiến thức", previous=card.topic), root=tmp_path)
    assert not result.sources and not result.clips and result.scope == "missing"


def test_study_cards_api_is_metadata_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(kb, "DEFAULT", tmp_path / "index")
    client = TestClient(create_app(tmp_path / "class.sqlite3"), base_url="http://127.0.0.1")
    response = client.get("/api/v1/study-cards")
    assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
    cards = response.json()
    assert cards and all(set(c) == {"topic", "group", "publisher", "objective", "prompt", "section"}
                         for c in cards)
    assert (tmp_path / "index" / "state.json").exists()


def test_shelf_terms_are_opt_in_metadata_and_honor_revocation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = tmp_path / "index"
    monkeypatch.setattr(kb, "DEFAULT", root)
    client = TestClient(create_app(tmp_path / "class.sqlite3"), base_url="http://127.0.0.1")
    url = "/api/v1/study-cards?include_terms=true"
    response = client.get(url)
    assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
    cards = {r["topic"]: r for r in response.json()}
    assert "liên ba giả" in cards["ref-omt-three-two"]["terms"]
    assert "đối âm 2 1" in cards["ref-omt-weak"]["terms"]
    assert "vocal punch in" in cards["ref-sos-punch"]["terms"]
    assert all(set(c) <= {"topic", "group", "publisher", "objective", "prompt", "section", "terms"}
               for c in cards.values())
    kb.remove("omt-three-two", root)
    assert all(c["topic"] != "ref-omt-three-two" for c in client.get(url).json())
