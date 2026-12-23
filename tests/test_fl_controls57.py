from pathlib import Path

import pytest
from api.coaching import Question,coach
from coach import knowledge as kb
from coach.intent import parse


@pytest.mark.parametrize("query,expected",[
    ("Em cần đánh dấu đoạn điệp khúc trong Playlist để lần sau tìm đúng chỗ đó","fl-playlist"),
    ("Muon them moc tren playlist cho doan do thi lam sao","fl-playlist"),
    ("Gắn marker cho chorus trên Playlist ở đâu?","fl-playlist"),
    ("Kéo một nốt sang phải trong Piano roll có làm nó phát trễ hơn không?","fl-piano"),
    ("Trong piano roll doi not sang trai la doi gi?","fl-piano"),
    ("Dịch nốt sớm hơn trong Piano roll có đổi độ dài không?","fl-piano"),
    ("Trong Quantizer chỉnh Start time kéo đầu nốt gần vạch hơn được không?","fl-quant"),
    ("Giảm Start time trong Quantize thì có còn gần lưới không?","fl-quant"),
])
def test_control_has_priority_over_context(tmp_path: Path,query: str,expected: str,
                                            monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DAW_FL_CONTROLS_PREVIEW","1")
    reply=coach(Question(question=query,daw="FL Studio"),root=tmp_path)
    assert reply.sources and reply.sources[0].id.partition(":")[0]==expected
    assert reply.next_action and reply.verify and reply.limitations and not reply.observations
    terms={"fl-playlist":["Alt+T","Playlist"],"fl-piano":["thân nốt","độ dài"],"fl-quant":["Start time","Sensitivity"]}
    assert all(t in reply.next_action for t in terms[expected])
    assert {c.text for c in reply.claims if c.kind=="procedure"}=={reply.summary}
    for text in (reply.summary,reply.next_action,reply.verify):
        assert [c.evidence for c in reply.claims if c.text==text]==[[reply.sources[0].id]]
    kb.remove(expected,tmp_path)
    assert not kb.search(query,tmp_path,daw="FL Studio")[1]


@pytest.mark.parametrize("query",[
    "Em thấy chỗ đó nghe kỳ", "Kéo mép phải của nốt trong Piano roll để tăng độ dài",
    "Quantize End time hay Start time giữ đuôi nốt?",
    "Trong Quantizer chỉ tác động nốt gần lưới với Sensitivity",
    "Em muốn bỏ chọn nốt trong Piano roll", "Bài của em đoạn đó có bị clipping không?",
    "Dời marker trong Newtime sang phải", "Đổi tempo trong Playlist cho đoạn đó",
    "Ableton Live: kéo nốt sang phải trong piano roll",
])
def test_ambiguous_questions_and_other_controls_preserve_route(query: str,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DAW_FL_CONTROLS_PREVIEW",raising=False)
    original=parse(query)
    monkeypatch.setenv("DAW_FL_CONTROLS_PREVIEW","1")
    assert parse(query)==original
