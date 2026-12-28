from dataclasses import replace
from io import BytesIO
import mido
import pytest

from tests.test_review150 import midi, http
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

@pytest.mark.parametrize("key",["exercise","follow_up","self_check","hypothesis","explanation","uncertainty"])
@pytest.mark.parametrize("basis",["gain","uncertain"])
def test_inferred_content_all_fields(key,basis):
    for follow in ("","easier","reversed"):
        p=replace(packet(),intent="WAV",basis=basis,follow=follow)
        allowed=dict(valid(p),hypothesis="Có thể mức phát làm lệch lựa chọn.")
        assert validate(p,allowed)
        for subject in ("đàn dây","guitar","piano","kèn hơi","tiếng sáo","tiếng vỗ tay"):
            line=f"Có thể lúc nghe cùng mốc bạn thấy thêm {subject}"+("?" if key=="follow_up" else ".")
            with pytest.raises(ValueError,match="scope"):
                validate(p,dict(allowed,**{key:line}))
        if basis=="uncertain":
            with pytest.raises(ValueError,match="scope"):
                validate(p,dict(allowed,hypothesis="Có thể hai bản trùng trong sai số."))


def test_trap_is_an_explicit_exercise(http):
    from tests.test_overnight151 import drum
    a=drum(77,94,88)
    def pair(b,**params):
        return http.post("/api/v1/inspect14",content=a+b,params=dict(ext="mid",size=len(a),
            expected=revision(a),aligned=True,style="Trap",goal="groove",**params),headers={"x-teacher15":"preview"})
    b=drum(78,89,82)
    assert pair(b,exercise="dynamics").status_code==422
    assert pair(b,exercise="dynamics",mapping="other").status_code==422
    legacy=pair(b).json()
    assert not legacy["drums"]["confirmed"] and "snare" not in legacy["card"]["measured"]
    assert "Chưa xác nhận" in legacy["card"]["limit"]
    general=pair(b,exercise="free").json()
    assert "drums" not in general and "lưới" in general["card"]["method"]
    before=None
    for v in (82,88):
        r=pair(drum(78,89,v),exercise="dynamics",mapping="gm10").json()
        t=r["teacher15"]
        p=t["preview"]
        assert p["basis"]=="dynamics" and p["revision"]!=before
        before=p["revision"]
        assert r["drums"]["ok"] is (v==88)
        assert p["facts"][0]==r["card"]["measured"]==r["drums"]["why"]
        assert f"snare {v-88:+d}" in p["facts"][0] and "MIDI chưa" in p["constraints"][1]
        assert p["steps"]==[r["card"]["action"]] and "808" not in p["steps"][0]
        if v==82:
            assert "Khôi phục lực snare theo A" in p["steps"][0]
        f=http.post("/api/v1/teacher15/follow",json=dict(id=t["id"],choice="easier")).json()["preview"]
        assert all(f[k]==p[k] for k in ("facts","steps","basis","constraints","revision"))


@pytest.mark.parametrize("key",["tick","ticks","sustain","other"])
def test_check_every_drum_event(key):
    from coach.focus15 import drum_check
    notes=[dict(channel=10,pitch=k,tick=i*120,ticks=90,sustain=0.,velocity=74) for i,k in enumerate((36,42,38,60))]
    b=[dict(x) for x in notes]
    b[0]["velocity"]+=9
    b[1]["velocity"]-=3
    assert drum_check(dict(notes=notes),dict(notes=b))["ok"]
    b[3]["velocity" if key=="other" else key]+=1
    assert not drum_check(dict(notes=notes),dict(notes=b))["ok"]
