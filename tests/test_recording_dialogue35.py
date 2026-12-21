from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.mark.parametrize("first,reply,sid", [
    ("Quên bấm Record trong FL", "Nốt MIDI", "fl-score-log"),
    ("Quên bấm Record trong FL", "Em chơi bằng bàn phím MIDI", "fl-score-log"),
    ("Thu trong FL Studio thế nào?", "MIDI", "fl-record"),
    ("Em muốn ghi trong FL", "Âm thanh từ micro", "fl-record-track"),
    ("Em muốn ghi trong FL", "Vặn núm", "fl-record-move"),
    ("Bấm Record trong FL Studio như thế nào?", "automation", "fl-record-move"),
])
def test_short_answer_finishes_only_the_pending_record_task(
    first: str, reply: str, sid: str, tmp_path: Path,
) -> None:
    pending = coach(Question(question=first, previous="ref-ff-c-attack"), root=tmp_path)
    assert pending.scope == "missing" and pending.choices and not pending.sources
    assert not pending.observations and not pending.clips
    lesson = coach(Question(question=reply, previous=pending.topic), root=tmp_path)
    assert lesson.sources and lesson.sources[0].id.startswith(sid + ":")
    assert not lesson.choices
    deep = coach(Question(question="Tại sao lại như vậy?", previous=lesson.topic), root=tmp_path)
    assert deep.sources == lesson.sources


def test_a_missed_take_cannot_turn_into_a_note_or_a_measurement(tmp_path: Path) -> None:
    first = coach(Question(question="Lỡ quên nhấn Rec trong FL"), root=tmp_path)
    assert first.choices == ["Nốt MIDI", "Âm thanh từ micro"]
    mic = coach(Question(question="micro", previous=first.topic), root=tmp_path)
    assert mic.scope == "missing" and not mic.topic and not mic.choices
    assert "tệp" in mic.next_action and not mic.sources
    for text in ("Đo peak ở giây 2", "Ghi MIDI trong Cubase", "Lỡ quên Record trong Ableton Live"):
        result = coach(Question(question=text, previous=first.topic), root=tmp_path)
        assert not result.sources and not result.choices and not result.observations
    changed = coach(Question(question="Pro-Q 4 Dynamic EQ", previous=first.topic), root=tmp_path)
    assert changed.sources[0].id.startswith("ff-q-dynamic:")
    kb.remove("fl-score-log", tmp_path)
    blocked = coach(Question(question="Nốt MIDI", previous=first.topic), root=tmp_path)
    assert not blocked.sources and not blocked.choices


def test_world_without_a_named_daw_does_not_imply_fl_studio(tmp_path: Path) -> None:
    pending = coach(Question(question="Quên bấm Record"), root=tmp_path)
    assert not pending.choices and not pending.sources and not pending.topic
    ear = coach(Question(question="Nốt MIDI", previous="recover-source-fl", context="ear"), root=tmp_path)
    assert not ear.choices and ear.scope == "ear"
