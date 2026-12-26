"""Use written spellings for the learner's key, even for enharmonic pitches."""
from pathlib import Path

import pytest

from coach.chord_search import symbol_exercise


@pytest.mark.parametrize("symbol, line", [
    ("Bb7#9", "nâng bậc 9 từ C lên C♯"),
    ("F♯7(♭5)", "hạ bậc 5 từ C♯ xuống C"),
    ("G7 b9", "hạ bậc 9 từ A xuống A♭"),
    ("E♭7♯5", "nâng bậc 5 từ B♭ lên B"),
    ("G♯7♯9", "nâng bậc 9 từ A♯ lên A♯♯"),
    ("D♭7b9", "hạ bậc 9 từ E♭ xuống E♭♭"),
])
def test_altered_degree(symbol: str, line: str) -> None:
    assert line in symbol_exercise(symbol, "mtlab-altered")


@pytest.mark.parametrize("symbol, degree", [
    ("D♭maj13", "Bậc bảy C"), ("Db13", "bậc bảy C♭"), ("Dbm13", "bậc bảy C♭"), ("DbM13", "bậc bảy C"),
])
def test_thirteenth(symbol: str, degree: str) -> None:
    exercise = symbol_exercise(symbol, "mtlab-symbols")
    assert "bậc 13 là B♭" in exercise and degree.lower() + "." in exercise.lower()


@pytest.mark.parametrize("symbol", ["A7 B5", "G7alt", "G7b5 G7#5", "C13.wav", "C6", "Dm13 G13"])
def test_no_guess_on_ambiguous_symbols(symbol: str) -> None:
    assert not symbol_exercise(symbol, "mtlab-symbols")
    assert not symbol_exercise(symbol, "mtlab-altered")


def test_current_chapter_required_for_pitch_exercise(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    from coach.knowledge import remove
    q = Question(question="Đọc ký hiệu Bb7#9 trong jazz")
    result = coach(q, root=tmp_path)
    assert "từ C lên C♯" in result.next_action
    assert "Giữ D và A♭" in result.next_action
    assert "G7" not in result.summary
    assert any(c.kind == "explanation" and c.text == result.explanation for c in result.claims)
    assert not result.observations and not result.clips
    remove("mtlab-altered", tmp_path)
    assert "từ C lên C♯" not in coach(q, root=tmp_path).next_action
