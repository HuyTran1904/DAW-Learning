from pathlib import Path

import pytest

from api.coaching import coach, Question
from coach import knowledge as kb


@pytest.mark.parametrize("name",["Simpler","Operator"])
def test_recall_distinguishes_sections_of_one_manual(tmp_path: Path,name: str) -> None:
    a=coach(Question(question="Ableton "+name),root=tmp_path)
    assert a.sources[0].section==name
    q=Question(question="Tại sao lại như vậy?",previous=a.topic)
    b=coach(q,root=tmp_path)
    assert a.sources==b.sources and a.topic==b.topic
    assert b.explanation!=a.explanation and name in b.explanation and b.practice
    kb.remove("live-instruments",tmp_path)
    assert not coach(q,root=tmp_path).sources


def test_ambiguous_legacy_reference_requires_clarification(tmp_path: Path) -> None:
    r=coach(Question(question="Em chưa hiểu lắm",previous="ref-live-instruments"),root=tmp_path)
    assert not r.sources and r.scope=="missing"


@pytest.mark.parametrize("query,section",[
    ("âm tựa đi trước nốt đích","Appoggiatura"),
    ("cách dùng nốt thoát trong một câu hát","Escape Tone"),
    ("làm thế nào nhận dạng quãng ba thứ","Introduction to Intervals"),
    ("cách nhận biết đoạn khép về hòa âm","Harmonically Closed and Open Sections"),
    ("cách phân tích hợp âm jazz thiếu gốc","How to Analyze Jazz Chords"),
    ("đổi cỡ FFT bằng fftSize","AnalyserNode · fftSize"),
    ("thiết lập trễ delayTime trên Web Audio","DelayNode · delayTime"),
    ("làm sao chọn đáp ứng xung trong web audio","ConvolverNode · buffer"),
    ("làm sao đặt mốc thời gian trên playlist","Time markers"),
    ("FL xuất từng insert thế nào","Split mixer tracks"),
    ("FL Studio stereo separation","Mixer · Mono vs Stereo"),
    ("tôi cần nghe phần mid của stereo shaper","MID"),
])
def test_section_language(tmp_path: Path,query: str,section: str) -> None:
    _,rows=kb.search(query,tmp_path)
    assert rows and rows[0]["section"]==section


def test_musical_operation_outranks_genre_alone(tmp_path: Path) -> None:
    r=coach(Question(question="Đổi voicing piano trong neo-soul"),root=tmp_path)
    assert r.sources[0].section=="four possible voicings"


def test_offline_report_fails_when_any_answer_is_wrong() -> None:
    from tools.coach_eval import passed
    assert not passed({"answers":[]})
    assert not passed({"answers":[{"ok":True},{"ok":False}]})
    assert passed({"answers":[{"ok":True}]})
