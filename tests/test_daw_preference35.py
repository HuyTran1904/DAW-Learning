from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from pydantic import ValidationError
from api.coaching import Question, coach
from api.study_catalog import study_cards
from coach import knowledge as kb


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("workstations")


@pytest.mark.parametrize(("question", "expected"), [
    ("Cắt một nốt dài thành nhiều nốt ngắn", "fl-chopper"),
    ("Muốn kéo nốt cho liền tiếng đến nốt tiếp theo", "fl-articulate"),
    ("Chèn một tiếng gõ nhẹ ngay trước snare", "fl-flam"),
    ("Rải hợp âm qua hai quãng tám", "fl-arp"),
    ("Quạt dây hợp âm giống guitar", "fl-strum"),
    ("Vẽ đường cho núm cutoff tự mở dần", "fl-automation"),
    ("Trong Live 12 chèn một tiếng gõ nhẹ ngay trước snare", "live-midi-ornament"),
    ("Muốn kéo nốt cho liền tiếng đến nốt tiếp theo trong Ableton", "live-midi-span"),
    ("Ngũ cung", "lm-pentatonic"),
])
def test_fl_studio_context(library: Path, question: str, expected: str) -> None:
    result = coach(Question(question=question, daw="FL Studio"), root=library)
    assert result.sources and result.sources[0].id.split(":")[0] == expected
    assert result.practice and result.verify


def test_explicit_selection_and_followup_keep_source(library: Path) -> None:
    question = "Muốn kéo nốt cho liền tiếng đến nốt tiếp theo"
    live = coach(Question(question=question, daw="Ableton Live"), root=library)
    assert live.topic == "ref-live-midi-span"
    for prompt in ("ôn kiến thức", "nghe ví dụ A/B"):
        review = coach(Question(question=prompt, daw="FL Studio", previous=live.topic), root=library)
        assert review.sources == live.sources
    assert review.clips
    result = coach(Question(question="Xuất từng kênh thành WAV", daw="Ableton Live"), root=library)
    assert not result.sources and "Ableton Live" in result.summary
    explicit = coach(Question(question="Xuất từng kênh thành WAV trong FL Studio", daw="Ableton Live"), root=library)
    assert explicit.sources[0].id.startswith("fl-export:")


def test_no_stale_workstation_lesson_or_untrusted_preference(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        Question(question="Chopper", daw="FL Studio / private notes")
    cards = study_cards(tmp_path, include_daw=True, include_listening=True)
    from coach.mix_examples import LESSONS
    assert {card.topic for card in cards if card.listening} == {"ref-" + key for key in LESSONS}
    labels = {card.topic: card.daw for card in cards}
    assert labels["ref-fl-chopper"] == "FL Studio"
    assert labels["ref-live-midi-span"] == "Ableton Live"
    assert all(not daw for key, daw in labels.items() if key.startswith("ref-lm-"))
    kb.remove("fl-chopper", tmp_path)
    kb.rollback(tmp_path)
    assert all(card.topic != "ref-fl-chopper" for card in study_cards(tmp_path, include_listening=True))
    result = coach(Question(question="Cắt một nốt dài thành nhiều nốt ngắn", daw="FL Studio"), root=tmp_path)
    assert not result.sources
