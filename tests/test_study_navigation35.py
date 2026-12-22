from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.study_catalog import StudyCard
from tools import study_navigation35 as navigation


def test_public_navigation_requires_correct_chapter_and_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    cards = navigation.study_cards

    def sample_cards(root: Path, *, include_daw: bool = False) -> list[StudyCard]:
        return [card for card in cards(root, include_daw=include_daw)
                if card.topic in {"ref-fl-tune-note", "ref-mt-meter", "ref-omt-weak"}]

    monkeypatch.setattr(navigation, "study_cards", sample_cards)
    result = navigation.measure(tmp_path)
    assert result["cards"] == 3 and result["fl_cards"] == 1
    assert navigation.complete(result)
    assert result["beginner_prompts"] == 3
    for key in ("selected", "selected_explanations", "selected_checks",
                "selected_locators", "selected_without_measurement",
                "fl_cards", "fl_prompts", "fl_objectives", "fl_topic_changes"):
        assert not navigation.complete({**result, key: 0})
    # Diagnostic prompt ranking must not be conflated with opening an exact card.
    assert navigation.complete({**result, "prompt_first": 0})
