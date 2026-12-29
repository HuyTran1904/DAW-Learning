"""Only synthetic sentences. No retained or reconstructed provider answers."""
import asyncio
from dataclasses import replace
import json
from pathlib import Path
import sqlite3

import httpx
import pytest

from coach.budget11 import Budget
from coach import quota15, teacher15 as teacher
from tests.test_teacher15 import packet, valid, connected
from tools.live15 import rehearsal


def comparison(p:teacher.Packet) -> dict:
    return dict(valid(p),hypothesis="Có thể mức phát làm lệch lựa chọn.")


def wav(basis:str="gain",follow:str="") -> teacher.Packet:
    return replace(packet(),intent="WAV",basis=basis,follow=follow)


@pytest.mark.parametrize("basis,line",[
    ("gain","Hãy giữ nguyên mức phát khi đảo thứ tự nghe."),
    ("gain","So cùng một đoạn tại cùng một mốc sau khi cân mức."),
    ("gain","Thử nghe đoạn ngắn từ cùng điểm bắt đầu."),
    ("uncertain","Tập trung nghe ở cùng một vị trí."),
    ("uncertain","Hãy giữ nguyên vị trí khi so mức phát."),
])
def test_valid_comparisons(basis,line):
    p=wav(basis)
    assert teacher.validate(p,dict(comparison(p),explanation=line)).explanation==line


@pytest.mark.parametrize("line",[
    "Bản B có âm lượng lớn hơn bản A.",
    "Bản sau có mức phát nhỏ hơn.",
    "Khi cân mức, bản A vẫn to hơn bản B.",
    "Bạn vẫn nghe rõ sự khác biệt.",
    "Hai bản có dạng sóng khác nhau sau khi cân mức.",
    "Hai bản có tín hiệu khác nhau.",
    "Cùng mốc, bản sau có tiếng khác.",
    "Hai bản nghe giống nhau nên bạn không thể phân biệt.",
])
def test_false_negatives(line):
    p=wav()
    assert teacher.validate(p,comparison(p))
    with pytest.raises(ValueError,match="scope"):
        teacher.validate(p,dict(comparison(p),explanation=line))


@pytest.mark.parametrize("field",teacher.FIELDS)
@pytest.mark.parametrize("basis,line,code",[
    ("gain","Có thể tiếng đàn dây nổi lên khi đảo thứ tự","level_vocabulary"),
    ("gain","Có thể bản B có âm lượng lớn hơn","level_direction"),
    ("gain","Có thể bạn đã nghe thấy sự khác biệt","listener_assumption"),
    ("gain","Có thể hai bản có tín hiệu khác nhau","signal_content"),
    ("uncertain","Có thể hai bản trùng trong sai số","uncertain_match"),
    ("gain","Có thể đây là lựa chọn của mình","level_vocabulary"),
    ("gain","Có thể chỉ là lựa chọn của mình","level_vocabulary"),
    ("gain","Có thể chỉ là lựa chọn","level_vocabulary"),
    ("gain","Có thể bạn chỉ chú ý","level_topic"),
])
def test_field_diagnostics(field,basis,line,code):
    p=wav(basis,"easier")
    data=dict(comparison(p),**{field:line+("?" if field=="follow_up" else ".")})
    with pytest.raises(teacher.ScopeViolation) as err:
        teacher.validate(p,data)
    assert err.value.field==field and err.value.category==code
    assert err.value.args==("scope",)


@pytest.mark.parametrize("field",teacher.FIELDS)
def test_scope_receipt_has_codes_only(tmp_path:Path,field):
    p=wav()
    b=Budget(tmp_path/"simulation")
    epoch=quota15.approve(b,"matrix")
    marker="Câu thử riêng không được ghi lại."
    def reject(req):
        response=rehearsal(req).json()
        part=response["candidates"][0]["content"]["parts"][0]
        part["text"]=json.dumps(dict(json.loads(part["text"]),**{field:marker}))
        return httpx.Response(200,json=response)
    result=asyncio.run(teacher.generate(b,p,"3"*32,epoch,lambda:True,connected,
                        "G5",httpx.MockTransport(reject)))
    assert result["lesson"] is None
    audit=result["audit"]
    assert audit["gate"]=="scope" and audit["field_name"]==field
    assert audit["category"]=="level_vocabulary" and audit["field"]==teacher.FIELDS.index(field)
    with sqlite3.connect(b.file) as db:
        receipt,=db.execute("SELECT receipt FROM requests15").fetchone()
    assert marker not in json.dumps(result,ensure_ascii=False) and marker not in json.dumps(json.loads(receipt),ensure_ascii=False)
    assert json.loads(receipt)["field_name"]==field

@pytest.mark.parametrize("line",[
    "Sau khi cân mức dạng sóng hai bản khác nhau.",
    "Tín hiệu của bản B đã thay đổi.",
    "Bạn đã   nghe rõ hai bản.",
    "Bạn   vẫn nghe thấy khác biệt sau cân mức.",
    "Sau khi cân mức bạn phân biệt được hai bản.",
])
def test_signal_and_listener_verdicts(line:str):
    p=wav()
    with pytest.raises(teacher.ScopeViolation):
        teacher.validate(p,dict(comparison(p),explanation=line))

@pytest.mark.parametrize("basis,line,code",[
    ("gain","Khi nghe bản B bạn không nghe thấy khác biệt.","listener_assumption"),
    ("gain","Bạn không phân biệt hai bản.","listener_assumption"),
    ("gain","Em chưa nhận ra sự khác biệt.","listener_assumption"),
    ("gain","Hai bản có mức phát khác nhau sau khi cân mức.","level_mismatch"),
    ("gain","Sau khi cân mức hai bản vẫn chênh nhau.","level_mismatch"),
    ("gain","Bản sau vẫn có mức phát khác bản trước.","level_mismatch"),
    ("uncertain","Hai bản không có khác biệt sau khi cân mức.","uncertain_match"),
    ("uncertain","Hai bản không khác nhau sau khi cân mức.","uncertain_match"),
])
def test_unsupported_conclusions(basis:str,line:str,code:str):
    for turn in ("","easier"):
        p=wav(basis,turn)
        with pytest.raises(teacher.ScopeViolation) as error:
            teacher.validate(p,dict(comparison(p),explanation=line))
        assert (error.value.field,error.value.category)==("explanation",code)


def test_low_signal_limit_is_not_a_match():
    p=wav("uncertain")
    limit="Chưa đủ tín hiệu để kết luận hai bản giống nhau."
    assert teacher.validate(p,dict(comparison(p),uncertainty=limit))
    with pytest.raises(teacher.ScopeViolation):
        teacher.validate(p,dict(comparison(p),uncertainty=limit+" Hai bản giống nhau."))


def test_rechecking_is_not_a_listener_verdict():
    p=wav()
    assert teacher.validate(p,dict(comparison(p),follow_up="Sau khi cân mức bạn có nghe thấy khác biệt?"))
    assert teacher.validate(p,dict(comparison(p),exercise="Thử so mức phát khác nhau trước khi cân mức."))

def test_offline_scope_diagnostics_do_not_guess_or_expose_text(tmp_path:Path,monkeypatch,capsys):
    import sys
    from tools import live15
    b=Budget(tmp_path/"private")
    epoch=quota15.approve(b,"matrix")
    def reject(req:httpx.Request) -> httpx.Response:
        data=rehearsal(req).json()
        part=data["candidates"][0]["content"]["parts"][0]
        part["text"]=json.dumps(dict(json.loads(part["text"]),exercise="Thử nghe tiếng đàn mới ở cùng mốc."))
        return httpx.Response(200,json=data)
    result=asyncio.run(teacher.generate(b,wav(),"5"*32,epoch,lambda:True,connected,"G5",httpx.MockTransport(reject)))
    assert result["lesson"] is None and result["audit"]["gate"]=="scope"
    quota15.revoke(b,"matrix")
    monkeypatch.setattr(live15,"LIBRARY",tmp_path/"private")
    monkeypatch.setattr(sys,"argv",["tools.live15","--diagnostics"])
    def forbidden(*args,**kwargs):
        pytest.fail("Diagnostics must never open a connection or create permission")
    monkeypatch.setattr(teacher,"metadata",forbidden)
    monkeypatch.setattr(live15,"run",forbidden)
    monkeypatch.setattr(quota15,"approve",forbidden)
    private="Nội dung thử chưa kiểm tra"
    for mode in ("current","legacy","unexpected"):
        if mode!="current":
            a=dict(result["audit"])
            for key in ("category","field","field_name"):
                a.pop(key)
            if mode=="unexpected":
                a.update(category=private,field_name=private,field=0)
            with sqlite3.connect(b.file) as db:
                db.execute("UPDATE requests15 SET receipt=?",(json.dumps(a),))
        snapshot=b.file.read_bytes()
        assert live15.main()==0
        output=capsys.readouterr().out
        assert b.file.read_bytes()==snapshot and epoch not in output
        assert "tiếng đàn mới" not in output and private not in output
        report=json.loads(output)
        assert report["G5"]["gate"]=="scope" and report["G5"]["status"]=="rejected"
        assert report["G6"]["status"]=="not_sent"
        assert report["G5"]["field"]==("exercise" if mode=="current" else "unknown")
        assert report["G5"]["category"]==("level_vocabulary" if mode=="current" else "unknown")
