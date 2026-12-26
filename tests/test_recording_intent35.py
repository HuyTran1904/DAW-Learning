from pathlib import Path

import pytest

from coach import knowledge as kb


@pytest.mark.parametrize("question,sid", [
    ("Quên nhấn Record khi chơi MIDI trên FL Studio", "fl-score-log"),
    ("Trong FL, ghi lại thao tác vặn núm thay vì vẽ automation", "fl-record-move"),
    ("Xoá automation clip nhưng núm vẫn tự về vị trí cũ", "fl-init"),
    ("FL đếm ngược trước khi ghi nốt MIDI bằng cách nào?", "fl-count-in"),
    ("Chơi MIDI vào đúng Pattern đang ghi", "fl-record"),
    ("Chỉ ghi thao tác vặn núm và bỏ nốt MIDI", "fl-record-move"),
    ("Tạo đường automation clip", "fl-automation"),
])
def test_different_recording_goals(question: str, sid: str, tmp_path: Path) -> None:
    hits = kb.search(question, tmp_path)[1]
    assert hits and hits[0]["id"] == sid


@pytest.mark.parametrize("question", [
    "Quên bấm Record khi thu micro trong FL",
    "Lấy lại nốt giọng hát đã thu trong WAV",
    "Quên bấm Record khi thu MIDI trong Cubase",
    "Tôi muốn ghi âm vocal đã hát trước khi nhấn Record",
    "Cách phục hồi nốt vừa đàn trong Ableton Live",
])
def test_note_history_does_not_recover_audio_or_other_daws(question: str, tmp_path: Path) -> None:
    assert "fl-score-log" not in {r["id"] for r in kb.search(question, tmp_path)[1]}


def test_lost_notes_uses_same_manual_on_followup_and_respects_revocation(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach

    request = Question(question="Quên bấm Record khi đang chơi MIDI trong FL")
    answer = coach(request, root=tmp_path)
    assert answer.topic == "ref-fl-score-log"
    assert "không khôi phục giọng" in " ".join(answer.limitations)
    follow = Question(question="Tại sao lại như vậy?", previous=answer.topic)
    assert coach(follow, root=tmp_path).sources == answer.sources
    kb.remove("fl-score-log", tmp_path)
    assert not coach(follow, root=tmp_path).sources
    assert not coach(request, root=tmp_path).sources


@pytest.mark.parametrize("question", [
    "Quên bấm Record khi thu micro trong FL",
    "Quên nhấn Rec khi thu vocal trong FL Studio",
    "Tôi đã quên bật ghi khi thu giọng trong FL",
    "Quên thu âm qua mic trong Cubase",
    "Quen bam Record khi thu tieng guitar qua mic",
])
def test_unrecorded_sound_is_not_a_piano_roll_or_a_vocal_lesson(question: str, tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach

    answer = coach(Question(question=question, previous="ref-fl-score-log"), root=tmp_path)
    assert answer.scope == "missing" and "âm thanh" in answer.summary
    assert not answer.sources and not answer.observations and not answer.clips
    assert not answer.topic and not kb.search(question, tmp_path)[1]
    assert "tệp" in answer.next_action


def test_recover_without_a_medium_asks_first(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach

    a = coach(Question(question="Lỡ quên bấm Record trong FL"), root=tmp_path)
    assert a.scope == "missing" and "MIDI" in a.summary and "âm thanh" in a.summary
    assert not a.sources
