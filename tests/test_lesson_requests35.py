"""Use only queries derived from the public lesson directory."""
from pathlib import Path

import pytest

from coach import knowledge as kb
from coach.exercise_match import matching_exercise, matching_label


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("lesson_requests")


@pytest.mark.parametrize(("text", "sid"), [
    ("Em mới học, vì sao F♯ giảm đứng được trước Sol trưởng ạ?", "mtlab-diminished"),
    ("Em mới học, nhận xét nốt Fa trong C–F–E trên nền Đô trưởng thế nào ạ?", "mtlab-neighbor"),
    ("Em mới học, làm sao vặn núm sang phải mà tham số lại giảm ạ?", "fl-map"),
    ("Bạn giải thích giúp mình cách giữ tiếng lướt khi chỉnh giọng hát với nhé.", "fl-pitcher"),
    ("Cho em hỏi: phân biệt 3/4 và 6/8 bằng tai thì nên bắt đầu từ đâu?", "mt-meter"),
    ("Minh can huong dan cach chon do phan giai de dich not rat nho voi a", "fl-ppq"),
    ("Hướng dẫn cho tôi cách đảo chiều biến thiên của tham số so với bộ điều khiển", "fl-map"),
    ("Em mới bắt đầu. Vì sao tiếng Pulse mất hẳn khi Modifier chạm biên vậy ạ?", "fl-minisynth"),
])
def test_beginner_request_keeps_the_verified_lesson(library: Path, text: str, sid: str) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import coach, Question
    row = next(r for r in kb.catalog() if r["id"] == sid)
    assert kb.search(text, library, daw="FL Studio")[1][0]["id"] == sid
    reply = coach(Question(question=text, daw="FL Studio"), root=library)
    assert reply.sources[0].id == sid + ":" + row["section"]
    assert reply.practice and reply.verify and reply.limitations
    assert not reply.observations


def test_missing_product_is_still_a_choice_not_a_citation(library: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import coach, Question
    reply = coach(Question(question="Mình cần hướng dẫn cách kiềm một vùng gắt ngắt quãng với ạ"), root=library)
    assert reply.scope == "missing" and not reply.sources
    assert reply.choices and "Pro-Q 4" in reply.choices[0]


def test_context_and_revocation_are_checked_on_wrapped_questions(tmp_path: Path) -> None:
    q = "Em mới học, làm sao giữ tiếng lướt khi chỉnh giọng hát ạ?"
    assert not any(r["id"] == "fl-pitcher" for r in kb.search(q, tmp_path, daw="Audacity")[1])
    kb.remove("fl-pitcher", tmp_path)
    kb.rollback(tmp_path)
    assert not any(r["id"] == "fl-pitcher" for r in kb.search(q, tmp_path)[1])


@pytest.mark.parametrize("extra", [" trong file này", " ở giây 12", " bằng Audacity", " với A", " trên C♯", " không", " 日本語"])
def test_request_does_not_erase_constraints(extra: str) -> None:
    title = "So sánh độ dài hai nốt trên lưới"
    rows = [dict(id="x", section="1.1 Length", objective=title, exercise={"question": title})]
    text = "Em mới học, " + title + extra + "?"
    assert matching_label(text, rows) is None
    assert matching_exercise(text, rows) is None
    assert matching_label("Đừng " + title + " nhé", rows) is None


def test_meter_does_not_weaken_audio_window_validation() -> None:
    from coach.intent import parse
    assert not parse("Tự học nhịp 3/4 và 6/8 bắt đầu từ đâu?").clarify
    assert parse("Từ 3/4 và 6/8 giây nghe gì?").clarify
    assert parse("Mở từ 3/4 và 6/8").clarify
    assert parse("Cho em hỏi: đoạn từ 2 đến 4 giây thì sao?").time == (2.0, 4.0)


def test_xy_controller_is_not_an_abx_request(library: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    q = "Em mới học, trong Fruity X-Y Controller làm điểm điều khiển di chuyển chậm hơn ạ?"
    result = coach(Question(question=q, daw="FL Studio"), root=library)
    assert result.sources and result.sources[0].id.startswith("fl-xy:")
    for text in ("X là A hay B ạ?", "X là B?", q + " X là A?", "X là A trong Fruity X-Y Controller ạ?"):
        blocked = coach(Question(question=text, daw="FL Studio"), root=library)
        assert blocked.scope == "missing" and not blocked.sources and not blocked.clips


@pytest.mark.parametrize("query", [
    "Bass đi trước kick một chút thì nghe khác ra sao",
    "Kick đi sau bass một chút thì nghe khác ra sao",
    "Bass không đi sau kick một chút thì nghe khác ra sao",
    "Bass đi sau kick 20 ms thì nghe khác ra sao",
    "Muốn cho tiếng pad to dần trong ba ô thì làm thế nào",
    "Muốn cho tiếng pad nhỏ dần trong hai ô thì làm thế nào",
    "Có thể phân biệt nhịp 3/4 và 4/4 bằng tai thế nào",
])
def test_wording_preserves_direction_polarity_and_quantity(query: str) -> None:
    assert not matching_exercise(query, kb.catalog())


def test_equivalent_questions_in_distinct_chapters_are_not_unique() -> None:
    prompts = ["Bass lùi sau kick một chút nghe khác ra sao?",
               "Bass đi sau kick một chút thì nghe khác ra sao"]
    rows = [dict(id=str(i), section="Timing", exercise={"question": q}) for i, q in enumerate(prompts)]
    assert matching_exercise("Bass vào sau kick một chút thì nghe khác thế nào", rows) is None
    assert matching_exercise(prompts[0], rows) == ("0", "Timing")


def test_request_sentences_do_not_drop_file_or_tool_constraints() -> None:
    question = "Bass đi sau kick một chút thì nghe khác ra sao?"
    rows = kb.catalog()
    assert matching_exercise("Mình mới tập làm beat. " + question + " Xin giải thích đơn giản.", rows)
    for ending in (" Hãy giải thích chi tiết.", " Xin hướng dẫn và cho tôi ví dụ."):
        assert matching_exercise(question[:-1] + ending, rows) == matching_exercise(question, rows)
    for extra in ("Giải thích trong Logic Pro.", "Hãy giải thích đoạn từ 1 tới 2 giây.", "Cho ví dụ ở -6 dB."):
        assert matching_exercise(question + " " + extra, rows) is None


@pytest.mark.parametrize(("question", "sid"), [
    ("Làm sao xoay knob theo chiều kim đồng hồ mà giá trị đi xuống?", "fl-map"),
    ("Nên căn nhịp bao nhiêu để còn giữ độ nhún", "fl-quant"),
    ("Làm cách nào nhường chỗ cho giọng hát ở đúng một câu", "fl-balance"),
    ("Muốn cho tiếng pad to dần trong hai ô thì làm thế nào", "fl-automation"),
    ("Chuyển một câu nhạc sang vùng thấp để tránh nốt vượt tầm bằng cách nào", "fl-pr-limit"),
])
def test_new_topic_with_simple_explanation_request(library: Path, question: str, sid: str) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    from api.teaching import followup
    for previous in ("", "ref-fl-map", "mono"):
        request = Question(question=f"Em mới học làm nhạc. {question} Xin hướng dẫn đơn giản và cho em ví dụ.",
                           daw="FL Studio", previous=previous, marker=[0.0, 2.0])
        assert followup(request) == ""
        reply = coach(request, root=library)
        assert reply.sources and reply.sources[0].id.startswith(sid + ":")
        assert reply.practice and reply.verify and reply.limitations and not reply.observations


def test_explanation_alone_still_uses_previous_topic(library: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    from api.teaching import followup
    first = coach(Question(question="Làm sao vặn núm sang phải mà tham số lại giảm?", daw="FL Studio"),
                  root=library)
    for phrase in ("Xin hướng dẫn đơn giản và cho em ví dụ.", "Em chưa hiểu. Hãy giải thích đơn giản.",
                   "Em mới học làm nhạc. Xin hướng dẫn đơn giản và cho em ví dụ."):
        request = Question(question=phrase, previous=first.topic, daw="FL Studio")
        assert followup(request) == "simplify"
        assert coach(request, root=library).sources[0].id == first.sources[0].id


@pytest.mark.parametrize(("text", "expected"), [
    ("Làm sao chuyển từng lát trong Fruity Slicer thành nốt?", "fl-slicer"),
    ("Lam sao chuyen cac lat trong Fruity Slicer thanh not?", "fl-slicer"),
    ("Tách loop ra nhiều lát rồi đưa vào Piano roll trong FL", "fl-slicer"),
    ("Lật thứ tự nốt trong Piano roll FL", "fl-flip"),
    ("Lat thu tu not trong Piano roll FL", "fl-flip"),
])
def test_slices_are_distinct_from_flipping_notes(library: Path, text: str, expected: str) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    answer = coach(Question(question=text, daw="FL Studio"), root=library)
    assert answer.sources and answer.sources[0].id.startswith(expected + ":")
    assert answer.verify and answer.limitations and not answer.observations
