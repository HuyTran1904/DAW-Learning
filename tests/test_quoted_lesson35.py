"""Open course regressions only. Keep exact quoting distinct from measuring a file."""
from pathlib import Path

import pytest

from coach import knowledge as kb
from coach.intent import fold, parse


@pytest.mark.parametrize("sid", [
    "fl-midi-export", "fl-render", "mt-halfstepsandwholesteps", "fl-cc-import",
    "fl-score-log", "omt-internal", "fl-tune-slice", "fl-write-hook-line",
])
def test_ask_why_after_repeating_the_lesson(tmp_path: Path, sid: str) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import coach, Question

    chapter = next(r for r in kb.catalog() if r["id"] == sid)
    text = chapter["beginner"]
    for query in (f"Em mới học. {text} Vì sao vậy ạ?", f'Giải thích giúp em “{text}”', fold(f"{text} Tại sao vậy?")):
        hits = kb.search(query, tmp_path, daw="FL Studio")[1]
        assert hits and hits[0]["id"] == sid, query
        answer = coach(Question(question=query, daw="FL Studio", previous="mono", marker=[2, 3]), root=tmp_path)
        assert answer.sources and answer.sources[0].id == sid + ":" + chapter["section"]
        assert not answer.observations and answer.verify


def test_why_is_not_permission_to_change_daw_or_reopen_a_revoked_chapter(tmp_path: Path) -> None:
    sid = "fl-cc-import"
    text = next(r["beginner"] for r in kb.catalog() if r["id"] == sid)
    query = f"{text} Vì sao vậy?"
    assert not kb.search(query, tmp_path, daw="Ableton Live")[1]
    assert kb.search(query, tmp_path, daw="FL Studio")[1]
    kb.remove(sid, tmp_path)
    assert not kb.search(query, tmp_path, daw="FL Studio")[1]


def test_keep_the_measurement_and_do_not_assume_a_quote_is_an_instruction(tmp_path: Path) -> None:
    text = next(r["beginner"] for r in kb.catalog() if r["id"] == "fl-render")
    assert not kb.search(text + " Em cần kiểm tra mono của bản thu của em ở giây 4", tmp_path)[1]
    assert not kb.search("Không cần học " + text + " Vì sao vậy?", tmp_path)[1]
    assert parse("Như vậy có ổn không?").clarify
    assert parse("Kiểm tra mono giây 3 và giây 4").clarify


@pytest.mark.parametrize("query,expected", [
    ("Thay bộ tiếng trống trên một đoạn nhạc", "lm-what-are-these-sounds"),
    ("Chỉ em cách đổi bộ tiếng trống trên một đoạn trong FL Studio", "lm-what-are-these-sounds"),
    ("Bỏ tiếng một clip trong Playlist", "fl-mute-clip"),
    ("Trong FL em muốn tắt riêng một đoạn trống", "fl-mute-clip"),
])
def test_drum_kit_is_not_a_mute_action(tmp_path: Path, query: str, expected: str) -> None:
    for text in (query, fold(query)):
        assert kb.search(text, tmp_path, daw="FL Studio")[1][0]["id"] == expected
