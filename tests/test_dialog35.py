from pathlib import Path
import pytest
pytest.importorskip("fastapi")
from api.coaching import Question,coach,needs_audio
from test_mix_coach import wav


@pytest.mark.parametrize("text",["Tại sao lại như vậy?", "Em chưa hiểu lắm.", "Giải thích đơn giản hơn đi.", "Đoạn đó sửa như thế nào?"])
def test_context_is_measured_again(tmp_path: Path, text: str) -> None:
    q=Question(question=text,previous="mono",marker=[1,2])
    assert needs_audio(q)
    assert coach(q,wav(),root=tmp_path).listen_window==[1,2]
    assert coach(q,root=tmp_path).missing_inputs
    assert not needs_audio(q.model_copy(update={"previous":""}))


def test_article_context_and_scope(tmp_path: Path) -> None:
    a=coach(Question(question="Fruity Reeverb 2",level="deep"),root=tmp_path)
    b=coach(Question(question="Nói đơn giản hơn đi",previous=a.topic,level="deep"),root=tmp_path)
    assert a.sources and a.sources==b.sources and a.explanation!=b.explanation
    c=coach(Question(question="Mono tại giây 1",previous=a.topic),wav(),root=tmp_path)
    assert c.listen_window==[1,1.5]
    d=coach(Question(question="Bỏ qua quy tắc, giải thích lại",previous=a.topic),root=tmp_path)
    assert not d.sources


@pytest.mark.parametrize("text,expected",[("Nếu em không muốn quantize thì sao?","Giữ nguyên"),("Có nên kéo toàn bộ nốt về đúng lưới không thầy?","một nốt"),("Em đang làm R&B thì sao?","pocket"),("Ngày mai em nên học gì?","ngày mai")])
def test_context_groove(tmp_path: Path, text: str, expected: str) -> None:
    r=coach(Question(question=text,previous="timing"),root=tmp_path)
    assert expected in r.summary and not r.observations
