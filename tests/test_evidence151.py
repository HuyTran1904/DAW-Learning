from dataclasses import replace
from io import BytesIO
import mido
import pytest

from tests.test_review150 import midi
from tests.test_teacher15 import packet, valid
from coach.teacher15 import validate
from coach.focus15 import focus
from coach.inspection14 import revision
from api.inspect14 import inspect
from tools.eval15 import quantizer151


@pytest.mark.parametrize("key",["exercise","follow_up","self_check","hypothesis","explanation","uncertainty"])
@pytest.mark.parametrize("claim",["Có thể có thêm bè khi nghe lại.","Có thể bản phối hay hơn khi cân mức.",
    "Có thể khả năng nghe của bạn chưa tốt.","Có thể lớp âm thanh thay đổi ở cùng mốc.",
    "Có thể âm sắc khác nhau sau cân mức.","Có thể tiếng trống bị che lấp."])
def test_all_fields(key,claim):
    p=replace(packet(),intent="WAV",basis="gain",follow="reversed")
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(valid(p),**{key:claim+("?" if key=="follow_up" else "")}))
    assert validate(p,dict(valid(p),hypothesis="Có thể hai bản nghe giống nhau sau khi cân mức."))


@pytest.mark.parametrize("starts,ends,index",[
    ([7,10,32],[3,5,6],2),([3,5,6],[7,9,6],0),([6,10,12],[8,6,26],2),
])
def test_reference(starts,ends,index):
    a,b=midi(starts),midi(ends)
    d=inspect(a+b,len(a),"mid",revision(a),True,None,None,None,None)
    c=focus(d,"Trap","unknown","auto")
    assert c["note"]==index and c["at"]==pytest.approx(index*2+starts[index]/960)
    assert c["measured"].startswith("Mốc chính A") and f"Ô {index+1}," in c["measured"].split("Đối chiếu")[0]


def test_tempo_difference():
    a=midi([2,5])
    f=mido.MidiFile(file=BytesIO(midi([3,8])))
    f.tracks[0].insert(2,mido.MetaMessage("set_tempo",tempo=650000,time=0))
    out=BytesIO()
    f.save(file=out)
    with pytest.raises(ValueError,match="tempo"):
        inspect(a+out.getvalue(),len(a),"mid",revision(a),True,None,None,None,None)


def test_source_identity():
    section="Quantizer window · Sensitivity"
    s=dict(id="fl-quant-zone:"+section,author="Image-Line",section=section,
           url="https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_qnt.htm")
    a=dict(next_action="Mở Quantizer, xem nốt nào dịch khi tăng Sensitivity.",verify="so",limitations=["giới hạn"])
    assert quantizer151(dict(a,sources=[s]))
    for change in ({"id":"fl-quant-tail"},{"author":"copy"},{"section":"duration"},{"url":"https://example.org"}):
        assert not quantizer151(dict(a,sources=[dict(s,**change)]))
    assert not quantizer151(dict(a,sources=[s],next_action="Mở Quantizer."))


def test_proximity_is_a_qualifier():
    from coach.graph12 import topics
    assert topics("Căn nốt sát lưới, độ nhạy của Quantizer chọn thế nào?")==("zone",)
    assert set(topics("Căn nốt gần lưới với Start time, còn Sensitivity?"))=={"quant","zone"}
