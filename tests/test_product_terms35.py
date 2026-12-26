from pathlib import Path

import pytest

from api.coaching import coach, Question
from coach import knowledge as kb


@pytest.mark.parametrize("text,expected",[
    ("Reeverb 2 làm đuôi vang dày hay mỏng?","fl-verb2"),
    ("Đồng bộ Delay 3 với tempo của bài","fl-delay3"),
    ("Dùng Soft Clipper cho snare","fl-clipper"),
    ("Cài Peak Controller cho bass và kick","fl-peak"),
    ("Dùng IR phòng trong FL Studio","fl-convolver"),
    ("Pad cần lọc thông thấp trong FL Studio","fl-filter"),
    ("Dùng Stereo Enhancer để chỉnh lệch pha","fl-stereo"),
    ("Cách làm tiếng méo tròn với waveshaper","fl-waveshaper"),
    ("Chỉnh lowpass trong Web Audio với BiquadFilterNode","web-filter"),
    ("Cách nghe đáp ứng xung trên web audio","web-conv"),
])
def test_specific_product_or_workflow(text: str,expected: str,tmp_path: Path) -> None:
    result=coach(Question(question=text),root=tmp_path)
    assert result.sources and result.sources[0].id.split(":")[0]==expected
    kb.remove(expected,tmp_path)
    assert not any(s.id.startswith(expected+":") for s in coach(Question(question=text),root=tmp_path).sources)


@pytest.mark.parametrize("text,expected",[
    ("Bộ lọc thông thấp trong Web Audio","web-filter"),
    ("Cách dùng IR phòng trong trình duyệt","web-conv"),
    ("Dùng lọc thông thấp với SciPy khi đổi tần số lấy mẫu","resample"),
    ("Bật MIDI controller điều khiển pad kick","fl-fpc"),
])
def test_workflow_precedes_incidental_product_terms(text: str,expected: str,tmp_path: Path) -> None:
    result=coach(Question(question=text),root=tmp_path)
    assert result.sources and result.sources[0].id.split(":")[0]==expected


@pytest.mark.parametrize("query",["Bộ lọc thông thấp của Ableton Live","Cách tạo automation trong Ableton Live","Ableton Live quantize"])
def test_other_daw_does_not_suggest_an_unrelated_fl_effect(tmp_path: Path,query: str) -> None:
    result=coach(Question(question=query),root=tmp_path)
    assert not any(r.id.startswith("fl-") for r in result.sources)
