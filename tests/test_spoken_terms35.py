from pathlib import Path

import pytest

from coach import knowledge as kb
from coach.task_concepts import facets

def test_start_time_and_velocity() -> None:
    assert "Start knob" in facets("Các nốt hợp âm không cùng lúc")
    assert "Graph Editor" not in facets("Hi hat lúc vào đoạn điệp khúc")
    assert "Graph Editor" in facets("Hi hat thay đổi lực nhấn vào điệp khúc")


@pytest.mark.parametrize("question,expected",[
    ("Khoảng cách hạt lúc phát liên quan gì đến tốc độ?","fl-granulizer"),
    ("Khi hát lúc mạnh lúc nhẹ có liên quan đến lực hơi không?",None),
    ("Lúc hát to nhỏ, làm sao giữ hơi?",None),
    ("Nhấn hi-hat xen kẽ to nhẹ","fl-velocity"),
    ("Chỉnh velocity hi hat cho đúng groove","fl-velocity"),
    ("Làm sao để tiếng echo bám vào tốc độ đang thay đổi trong project?","fl-delay3"),
    ("Cho tiếng delay theo BPM trong FL","fl-delay3"),
    ("Tiếng vọng bám tempo trên Web Audio","web-delay"),
    ("Echo đổi theo nhịp trong trình duyệt","web-delay"),
])
def test_accent_and_context(question:str,expected:str|None,tmp_path:Path) -> None:
    _,found=kb.search(question,tmp_path)
    if expected:
        assert found and found[0]["id"]==expected
    else:
        assert not any(r["id"]=="fl-velocity" for r in found)
        assert "Graph Editor" not in facets(question)
