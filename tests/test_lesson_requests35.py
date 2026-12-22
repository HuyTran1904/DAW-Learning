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
