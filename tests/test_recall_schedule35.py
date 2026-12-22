"""Review a public chapter, never a previous WAV or a cached explanation."""
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach, needs_audio
from api.study_catalog import study_cards
from coach import knowledge as kb
from test_mix_coach import wav


@pytest.mark.parametrize("question", [
    "Tạo Pattern mới trong FL Studio",
    "Trong FL Studio, Pattern Seed dùng để làm gì?",
    "Slip Edit trong FL Studio",
    "Giải thích hợp âm 6 và 13 khác nhau thế nào",
])
def test_reopen_using_current_public_question_and_the_same_chapter(tmp_path: Path, question: str) -> None:
    response = coach(Question(question=question, daw="FL Studio"), root=tmp_path)
    cards = {card.topic: card for card in study_cards(tmp_path)}
    assert response.review_topic in cards
    assert response.sources[0].section == cards[response.review_topic].section
    repeat = Question(question="ôn kiến thức", previous=response.review_topic)
    assert not needs_audio(repeat)
    replay = coach(repeat, root=tmp_path)
    assert replay.sources == response.sources
    assert replay.review_topic == response.review_topic
    assert replay.verify and replay.practice and not replay.observations
    kb.remove(response.sources[0].id.split(":")[0], tmp_path)
    revoked = coach(repeat, root=tmp_path)
    assert not revoked.review_topic and not revoked.sources


def test_never_reopen_measurements_or_missing_evidence_as_lessons(tmp_path: Path) -> None:
    q = Question(question="Kiểm tra mono ở giây 4")
    measured = coach(q, wav(), root=tmp_path)
    assert measured.observations and not measured.review_topic
    assert not coach(q, root=tmp_path).review_topic
    assert not coach(Question(question="X là A hay B?"), root=tmp_path).review_topic
