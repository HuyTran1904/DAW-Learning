from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import coach, Question, kb


@pytest.mark.parametrize("q,source",[
    ("Xuất WAV trong FL Studio","fl-render"),
    ("Cách export FLAC của project FL Studio","fl-render"),
    ("Tôi muốn export mp3 cả bài thay vì Pattern", "fl-render"),
    ("Render từ MIDI sang WAV để gửi bạn nghe", "fl-render"),
    ("Xuất bài hoàn chỉnh để nghe trên máy khác", "fl-render"),
    ("Xuất từng kênh Mixer thành WAV riêng", "fl-export"),
    ("Export stems WAV trong FL Studio", "fl-export"),
    ("Export individual mixer tracks to WAV", "fl-export"),
    ("Xuất MIDI riêng từng kênh", "fl-midi-export"),
    ("Làm thế nào để xuất MIDI từ Pattern?", "fl-midi-export"),
])
def test_export_format_and_scope(tmp_path: Path, q: str, source: str) -> None:
    result = coach(Question(question=q), root=tmp_path)
    assert result.sources and result.sources[0].id.startswith(source+":")
    if source=="fl-render":
        assert "Total Time" in result.next_action
        assert "MIDI file" not in result.model_dump_json()
        kb.remove(source,tmp_path)
        assert not coach(Question(question=q), root=tmp_path).sources


def test_export_in_other_workstation(tmp_path: Path) -> None:
    reply = coach(Question(question="Export WAV trong Ableton Live"), root=tmp_path)
    assert not any(s.id.startswith("fl-") for s in reply.sources)

@pytest.mark.parametrize("question,steps", [
    ("Xuất WAV riêng từng insert trong Mixer", ("WAV", "Split mixer tracks", "Start")),
    ("Xuất MIDI nhiều kênh trong FL", ("bản sao", "Prepare for MIDI export", "MIDI Out", "ghi đè")),
    ("Xuất MIDI một câu trong Piano roll", ("Piano roll", "Export as MIDI file")),
])
def test_export_action_teaches_reversible_steps(tmp_path: Path, question: str, steps: tuple[str, ...]) -> None:
    reply = coach(Question(question=question, daw="FL Studio"), root=tmp_path)
    assert all(step in reply.next_action for step in steps)
    assert reply.verify and reply.limitations
    if "Prepare for MIDI export" in reply.next_action:
        assert reply.next_action.index("bản sao") < reply.next_action.index("Prepare for MIDI export")
