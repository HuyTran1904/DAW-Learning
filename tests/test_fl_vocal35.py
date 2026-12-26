from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("fl_vocal")


@pytest.mark.parametrize(("sid", "prompts"), [
    ("fl-tune-note", ["NewTone nâng vài cent cho riêng một chữ thế nào?", "Chỉnh riêng một nốt hát không bám nửa cung"]),
    ("fl-tune-join", ["Làm mềm chỗ chuyển nốt trong NewTone", "Transition của NewTone có làm đổi chỗ luyến không"]),
    ("fl-tune-vowel", ["Formant trong NewTone đổi cái gì", "Giữ nốt mà đổi màu nguyên âm"]),
    ("fl-tune-slice", ["NewTone gộp hai nốt hát thành một thì làm sao", "Cắt một khối thành hai nốt trong NewTone"]),
    ("fl-tune-edge", ["Chỉnh đuôi chữ trong NewTone", "Làm sao kéo mép nốt trong NewTone mà nốt sau không chạy theo"]),
    ("fl-tune-score", ["Biến giọng hát thành MIDI trong FL Studio", "Muốn chuyển câu hát từ NewTone sang Piano roll"]),
    ("fl-tune-floor", ["Pitcher Min để làm gì?", "Pitcher bắt nhầm tiếng trầm ngoài giọng"]),
    ("fl-tune-scale", ["Cách chọn gam cho Pitcher", "Pitcher kéo nhầm nốt ngoài gam"]),
    ("fl-tune-pass", ["Bỏ sửa một nốt trong Pitcher", "Bypass từng nốt khác bỏ chọn nốt thế nào trong Pitcher"]),
    ("fl-tune-harmony", ["Cách tạo bè bằng MIDI trong Pitcher", "Làm sao nối MIDI Out cho Pitcher"]),
    ("fl-tune-ref", ["Pitcher REF chọn L hay R khi hát stereo", "Independent của Pitcher hoạt động ra sao"]),
])
def test_vocal_task_and_named_control(library: Path, sid: str, prompts: list[str]) -> None:
    row = next(r for r in kb.catalog() if r["id"] == sid)
    for text in [*prompts, row["exercise"]["question"], row["objective"]]:
        answer = coach(Question(question=text, daw="FL Studio"), root=library)
        assert answer.topic == "ref-" + sid, (text, answer.topic)
        assert answer.sources[0].id == sid + ":" + row["section"]
        assert answer.sources[0].url.startswith(row["url"] + "#:~:text=")
        assert answer.limitations and answer.practice and answer.verify
        assert not answer.observations and not answer.clips


def test_revoked_note_editor_is_not_generic_pitch_advice(tmp_path: Path) -> None:
    q = Question(question="NewTone Formant", daw="FL Studio")
    assert coach(q, root=tmp_path).topic == "ref-fl-tune-vowel"
    kb.remove("fl-tune-vowel", tmp_path)
    kb.rollback(tmp_path)
    answer = coach(q, root=tmp_path)
    assert not answer.sources and answer.scope == "missing"


@pytest.mark.parametrize("question", [
    "Giọng hát của tôi có bị lệch tông không?",
    "Em hát phô ở chữ nào?",
    "Giọng mình có bị sai nốt không?",
    "Mình hát đúng cao độ chưa?",
    "Bản thu vocal của em có bị chênh phô không?",
    "Giong em co dung tong khong?",
    "Em hát có lệch nốt ở 0:03 không?",
])
def test_personal_pitch_requires_reference(library: Path, question: str) -> None:
    answer = coach(Question(question=question, daw="FL Studio"), root=library)
    assert answer.scope == "missing" and "MIDI" in " ".join(answer.missing_inputs)
    assert not answer.observations and not answer.sources and not answer.clips


@pytest.mark.parametrize(("question", "expected"), [
    ("Chuyển giọng em thành MIDI bằng NewTone thế nào?", "fl-tune-score"),
    ("NewTone Variation", "fl-newtone"),
    ("Pitcher Correction Speed", "fl-pitcher"),
    ("Pitcher bypass một nốt trong gam", "fl-tune-pass"),
    ("NewTone Formant", "fl-tune-vowel"),
    ("Pitcher REF", "fl-tune-ref"),
])
def test_specific_vocal_operation_overrides_stored_daw(library: Path, question: str, expected: str) -> None:
    answer = coach(Question(question=question, daw="Ableton Live"), root=library)
    assert answer.topic == "ref-" + expected
    assert not answer.observations


def test_spectrum_is_not_a_pitch_verdict() -> None:
    from api.coaching import _personal_pitch_check
    assert not _personal_pitch_check("Xem phổ giọng của em ở đâu?")
    assert not _personal_pitch_check("Xem phổ giọng em bằng công cụ gì?")
    assert _personal_pitch_check("Em hát phô ở đâu?")
