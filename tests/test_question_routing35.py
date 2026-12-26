from pathlib import Path

import pytest

from coach import knowledge as kb


# Variants of public lesson prompts. These are development checks, not acceptance cases.
@pytest.mark.parametrize(("query", "sid"), [
    ("Dấu hiệu gì cho biết bài hát vừa chuyển phần?", "pop-bury"),
    ("Em muốn nhường chỗ cho vocal ở đúng một câu thì làm thế nào?", "fl-balance"),
    ("Cách giữ tiếng lướt khi chỉnh vocal?", "fl-pitcher"),
    ("Tại sao hiệu ứng quét nghe như huýt sáo vậy?", "fl-flanger"),
    ("Lam the nao de tieng snare day hon ma van giu phach chinh?", "fl-flam"),
    ("Bass trễ hơn kick một chút thì nghe khác thế nào?", "fl-piano"),
    ("Các nốt liền kề đều cách nhau một cung thì nghe ra sao?", "lm-whole-tone"),
    ("Vì sao tiếng bè rộng hơn nhưng yếu đi khi nghe 1 loa?", "fl-stereo"),
])
def test_rephrased_public_questions(query: str, sid: str, tmp_path: Path) -> None:
    from api.coaching import Question, coach

    rows = kb.search(query, tmp_path)[1]
    assert rows and rows[0]["id"] == sid
    answer = coach(Question(question=query), root=tmp_path)
    assert answer.sources and answer.sources[0].id.startswith(sid + ":")
    assert answer.practice and answer.verify


@pytest.mark.parametrize(("query", "sid"), [
    ("Cách giữ tiếng lướt khi chỉnh vocal trong Audacity?", "fl-pitcher"),
    ("Lam the nao de tieng kick day hon ma van giu phach chinh?", "fl-flam"),
    ("Tại sao hiệu ứng quét không nghe như huýt sáo?", "fl-flanger"),
    ("Các nốt liền kề đều cách nhau nửa cung thì nghe ra sao?", "lm-whole-tone"),
    ("Bass sớm hơn kick một chút thì nghe khác thế nào?", "fl-piano"),
    ("Vì sao tiếng bè rộng hơn nhưng yếu đi khi nghe 2 loa?", "fl-stereo"),
])
def test_close_but_different_question_never_uses_prompt_route(
    query: str, sid: str, tmp_path: Path,
) -> None:
    rows = kb.search(query, tmp_path)[1]
    assert not any(r["id"] == sid and "exercise" in r["reason"] for r in rows)


def test_reworded_lesson_unavailable_after_removal_and_rollback(tmp_path: Path) -> None:
    query = "Cách giữ tiếng lướt khi chỉnh vocal?"
    kb.build(tmp_path)
    kb.remove("fl-pitcher", tmp_path)
    kb.rollback(tmp_path)
    assert not any(r["id"] == "fl-pitcher" for r in kb.search(query, tmp_path)[1])


def test_chord_symbols_levels_and_meter_cannot_collapse() -> None:
    from coach.exercise_match import key

    for a, b in [("C#", "C"), ("Ab", "A"), ("-6", "6"), ("3/4", "4/4"), ("4", "4.5")]:
        assert key("Nghe sự khác biệt khi đổi sang " + a) != key("Nghe sự khác biệt khi đổi sang " + b)
    assert not key("Nghe sự khác biệt khi đổi sang 日本語")
    assert key("Cách nghe nốt C♯ trong hợp âm") == key("Cách nghe nốt C# trong hợp âm")


def test_ambiguous_public_prompts_defer_to_ranked_search() -> None:
    from coach.exercise_match import matching_exercise

    prompt = "Làm sao giữ tiếng lướt khi chỉnh giọng hát?"
    rows = [dict(id="same", section=part, exercise={"question": prompt}) for part in ["a", "b"]]
    assert matching_exercise(prompt, rows) is None
    assert matching_exercise(prompt, rows[:1]) == ("same", "a")


@pytest.mark.parametrize(("query", "sid"), [
    ("Piano roll vẽ đúng gam nhưng gõ bàn phím MIDI lại sai gam", "fl-pr-scale"),
    ("Núm tự chạy mỗi khi lặp pattern", "fl-event"),
    ("Em muốn tìm sample trống trong Browser của FL Studio", "fl-folders"),
    ("Điểm nối hai đoạn bị hụt mức trong Audacity", "aud-crossfade-tracks"),
    ("Muốn bass hồi lại chậm hơn sau kick thì chỉnh gì trong FL?", "fl-peak"),
])
def test_specific_context_over_generic_controls(query: str, sid: str, tmp_path: Path) -> None:
    from api.coaching import Question, coach

    rows = kb.search(query, tmp_path)[1]
    assert rows and rows[0]["id"] == sid
    answer = coach(Question(question=query), root=tmp_path)
    assert answer.sources and answer.sources[0].id.startswith(sid + ":")
    assert not answer.observations and answer.limitations and answer.verify


@pytest.mark.parametrize(("query", "sid"), [
    ("Sao bass vào chậm hơn kick?", "fl-peak"),
    ("Mình nghe nhỏ đi", "aud-crossfade-tracks"),
    ("Mở sample trong Browser bằng Web Audio API", "fl-folders"),
    ("Trong Live của Ableton, núm tự chạy mỗi khi lặp pattern", "fl-event"),
    ("Vẽ đúng gam nhưng gõ bàn phím sai gam trong Audacity", "fl-pr-scale"),
])
def test_do_not_infer_unrelated_procedures(query: str, sid: str, tmp_path: Path) -> None:
    assert not any(r["id"] == sid for r in kb.search(query, tmp_path)[1])


def test_lessons_never_replace_explicit_listening_windows_or_device_context() -> None:
    from coach.intent import parse

    measured = parse("Sao bass trở lại chậm hơn sau kick ở 00:01–00:02")
    assert measured.kind == "measure" and measured.time == (1., 2.)
    assert parse("Sao điểm nối hai đoạn nghe nhỏ đi ở giây 1").time == (1.,)
    assert parse("Núm tự chạy mỗi khi lặp pattern ở giây 1 và 4").clarify
    assert parse("Kiểm tra giúp sao điểm nối hai đoạn nghe nhỏ đi").clarify
    assert not parse("Sao bass trở lại chậm hơn sau kick khi dùng compressor?").source
    assert not parse("Sao tìm sample trên browser Chrome?").source
