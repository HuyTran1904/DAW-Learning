from pathlib import Path

import pytest

from coach import knowledge as kb
from coach.intent import fold


def test_all_declared_fts_keys_can_be_reached_from_their_label() -> None:
    rows = kb.catalog()
    missing = set()
    for row in rows:
        for name in row.get("concepts", ()):
            if fold(name) not in kb.phrases(name) and fold(name) not in kb.declared_phrases(name, rows):
                missing.add(name)
    assert not missing


def test_catalog_keys_retain_order_and_word_boundaries() -> None:
    rows = kb.catalog()
    for spelling in ("Per-Project Links", "PER–PROJECT LINKS", "per project links", "per‑project links"):
        assert "per-project links" in kb.declared_phrases(spelling, rows)
    for invalid in ("super project links", "per-project linkset", "project per links"):
        assert "per-project links" not in kb.declared_phrases(invalid, rows)
    assert "chuyen du an sang may khac" not in kb.declared_phrases("Chuyển dự án sang phần mềm khác", rows)
    # A longer future label must work without increasing a fixed n-gram cap.
    name = "one two three four five six seven eight nine ten"
    assert kb.declared_phrases(name, [{"concepts": [name]}]) == {name}


def test_literal_match_cannot_bypass_daw_or_revocation(tmp_path: Path) -> None:
    text = "Per-project links trong FL Studio"
    version, rows = kb.search(text, tmp_path)
    assert rows[0]["id"] == "fl-external"
    for other in ("Audacity", "Ableton Live"):
        assert all(r["id"] != "fl-external" for r in kb.search(text.replace("FL Studio", other), tmp_path)[1])
    kb.remove("fl-external", tmp_path)
    assert kb.rollback(tmp_path) == version
    assert not any(r["id"] == "fl-external" for r in kb.search(text, tmp_path)[1])


@pytest.mark.parametrize("query", [
    "Dấu nối hai nốt cùng cao độ trên khuông nhạc khi chép từ Piano roll",
    "Nối hai nốt cùng cao độ qua vạch nhịp trong ký âm từ MIDI",
])
def test_notation_wins_over_piano_roll_context(query: str, tmp_path: Path) -> None:
    assert kb.search(query, tmp_path, daw="FL Studio")[1][0]["id"] == "mt-dotsandties"


def test_intro_does_not_create_a_new_pattern_or_remove_a_real_edit(tmp_path: Path) -> None:
    for prefix in ("Em là người mới", "Em mới học", "Mình mới bắt đầu"):
        for prompt, expected in (
            ("xem kênh nào trong pattern trong FL", "fl-project-picker"),
            ("tạo Pattern mới trong FL", "fl-pattern"),
            ("muốn học vẽ đường cho núm cutoff tự chạy trong FL", "fl-automation"),
            ("muốn học về gán núm MIDI trong FL", "fl-external"),
        ):
            for query in (prefix + ", " + prompt, fold(prefix + ", " + prompt)):
                assert kb.search(query, tmp_path)[1][0]["id"] == expected


def test_chord_extensions_do_not_disable_time_validation() -> None:
    from coach.intent import parse

    assert not parse("Hợp âm 6 và 13 là gì?").clarify
    assert parse("Hợp âm 6 và 13 giây").clarify
    assert parse("Hợp âm 6 và 13, nghe mono tại giây 3 và giây 4").clarify
    assert parse("Hợp âm 6 và 13, nghe mono ở giây 2").time == (2.,)


def test_recalled_excerpt_has_to_be_specific_and_unambiguous() -> None:
    from coach.exercise_match import matching_passage

    snippet = "Giữ một nốt qua nhiều hợp âm"
    row = dict(id="lesson", section="first", objective=snippet, beginner="", exercise={"question": ""})
    assert matching_passage("Giúp em " + snippet + " với ạ", [row]) == ("lesson", "first")
    assert not matching_passage(snippet, [row, dict(row, section="second")])
    assert not matching_passage("Giữ một nốt", [row])
    assert not matching_passage("Không muốn " + snippet, [row])
    assert not matching_passage("Giữ một nốt qua hai hợp âm", [row])
    second = dict(row, section="second", objective="Đổi hợp âm sau mỗi phách")
    assert not matching_passage(snippet + " hay " + second["objective"], [row, second])
    explanation = "Giữ lại nét giai điệu mà không cần vẽ lại từng nốt."
    chapter = dict(row, beginner=explanation)
    assert matching_passage(explanation + " Vì sao?", [chapter]) == ("lesson", "first")
    assert not matching_passage("Không muốn " + explanation, [chapter])
    assert not matching_passage("Giữ C# qua nhiều hợp âm khác nhau", [
        dict(row, objective="Giữ C qua nhiều hợp âm khác nhau"),
    ])


def test_restated_lesson_cannot_authorize_unavailable_instructions(tmp_path: Path) -> None:
    prompt = "Muốn tạo cú dồn ngắn trước phách mạnh thì làm thế nào?"
    assert kb.search(prompt, tmp_path, daw="FL Studio")[1][0]["id"] == "fl-step-roll"
    assert not kb.search(prompt, tmp_path, daw="Audacity")[1]
    assert not kb.search(prompt + " Trong Ableton Live.", tmp_path, daw="FL Studio")[1]
    kb.remove("fl-step-roll", tmp_path)
    assert not kb.search(prompt, tmp_path, daw="FL Studio")[1]

@pytest.mark.parametrize("text", [
    "Trong 3/4 số ở phía dưới nói cho mình điều gì?",
    "Bật Smart Disable trong FL có làm thay đổi dải dưới?",
    "Trộn trống kick với sub trong trap cho bớt tranh dải dưới",
])
def test_lower_range_is_not_a_drum_tail(text: str) -> None:
    from coach.task_concepts import facets

    for query in (text, fold(text)):
        assert "ADSR & Filtering" not in facets(query + " Cho em một ví dụ dễ hiểu.")
