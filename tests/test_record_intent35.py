"""Vietnamese trial requests are distinct from recording gestures."""
from pathlib import Path
import unicodedata

import pytest

from coach.intent import parse
from coach import knowledge as kb


@pytest.mark.parametrize("query,source", [
    ("Tôi muốn thử cổng MIDI Out trong FL Studio", "fl-midiout"),
    ("Thử dùng MIDI Out để gửi nốt sang plugin khác", "fl-midiout"),
    ("Em muốn thử MIDI Out trong Pitcher", "fl-tune-harmony"),
    ("Em mới thử chia hợp âm MIDI bằng Strum", "fl-strum"),
    ("Thử bật Input bàn phím MIDI", "fl-midi"),
    ("Thử MIDI bằng bàn phím máy tính", "fl-typing"),
    ("Dùng bàn phím máy tính để thử nốt trong FL", "fl-typing"),
    ("Em muốn thử tạo bè bằng MIDI trong Pitcher", "fl-tune-harmony"),
    ("Em muốn thử thu MIDI", "fl-record"),
    ("Em thu thử MIDI bằng bàn phím", "fl-record"),
    ("Thử ghi automation", "fl-record-move"),
    ("Em muốn thu MIDI ở gam thứ", "fl-record"),
    ("Em muon thu MIDI", "fl-record"),
    ("Thu MIDI bằng bàn phím máy tính", "fl-record"),
])
def test_trial_or_recording(tmp_path: Path, query: str, source: str) -> None:
    for text in (query, unicodedata.normalize("NFD", query)):
        assert kb.search(text, tmp_path, daw="FL Studio")[1][0]["id"] == source


def test_recording_intent_does_not_eat_ordinals_and_minor_keys() -> None:
    assert parse("Chuyển câu MIDI sang gam thứ").source != "fl-record"
    assert parse("Cổng MIDI Out thứ hai").source != "fl-record"
    assert parse("Thử nghe mono ở giây thứ hai").clarify
    assert parse("Thử nghe mono ở ô nhịp thứ 2", tempo=120, beats=4, beat_unit=4, first_beat=0).time == (2, 4)
    assert parse("Em quên thu MIDI").source == "fl-score-log"
    assert parse("Em quên thử MIDI Out").source != "fl-score-log"


@pytest.mark.parametrize("query,expected", [
    ("Toi muon thu cong MIDI Out trong FL", "fl-midiout"),
    ("Thu dung MIDI Out de gui not sang plugin khac", "fl-midiout"),
    ("Em muon thu MIDI Out trong Pitcher", "fl-tune-harmony"),
    ("Em muon thu tao be bang MIDI trong Pitcher", "fl-tune-harmony"),
    ("Thu bat Input ban phim MIDI", "fl-midi"),
    ("Em muon thu MIDI", "fl-record"),
    ("Em thu thu MIDI bang ban phim", "fl-record"),
    ("Em thu MIDI bang ban phim may tinh", "fl-record"),
    ("Quen thu MIDI thi co lay lai not duoc khong", "fl-score-log"),
    ("Em muon thu thu am thanh tu micro, quen bam Record", ""),
])
def test_ascii_try_needs_a_specific_action(tmp_path: Path, query: str, expected: str) -> None:
    hits = kb.search(query, tmp_path, daw="FL Studio")[1]
    assert (hits[0]["id"] if hits else "") == expected
