import pytest
from coach.clauses14 import parse, correction, advice_only


@pytest.mark.parametrize("text,props",[
    ("Tăng độ dài nốt và giảm velocity", [("length",1),("force",-1)]),
    ("Hạ velocity rồi kéo dài nốt", [("force",-1),("length",1)]),
    ("Đừng tăng tempo, hạ lực đánh", [("force",-1)]),
    ("Giảm velocity mà không tăng tốc độ", [("force",-1)]),
    ("Giảm độ dài nốt nhưng đừng đổi velocity", [("length",-1)]),
    ("Giảm veloci ty, tăng tốc độ 5 BPM", [("force",-1),("tempo",1)]),
])
def test_scoping(text,props):
    parts=parse(text)
    assert [(p.field,p.direction) for p in parts if p.operation=="edit"]==props
    assert all(p.raw in text for p in parts)


def test_no_loss_of_notation():
    a,b=parse("Đổi sang Fa♯ thứ và giảm -5 BPM")
    assert "♯" in a.raw and b.value==-5 and b.unit=="bpm"
    assert correction("Đổi sang 87 BPM, à nhầm, 92 BPM").endswith("92 BPM")
    assert "87" not in correction("Đổi sang 87 BPM, à nhầm, 92 BPM")


@pytest.mark.parametrize("text",["Thử nghĩ xem, tăng lên 90 BPM ổn k?", "Mình đang nghĩ đến việc đổi sang Đô thứ", "Chưa chốt 120 BPM"])
def test_opinion(text):
    assert advice_only(text)

def test_longer_is_not_a_longer_rest():
    from api.retrieval12 import contextual
    from coach.graph12 import ROUTES
    note=contextual(ROUTES["length"],"tang do dai not va giam velocity")
    assert "khoảng nghỉ" not in note.when and "ngân" in note.when
