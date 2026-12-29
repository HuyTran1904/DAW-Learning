"""Synthetic payloads only. Never use production credentials."""
import asyncio
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import httpx
import pytest

from coach import teacher15 as t
from coach import quota15 as q
from coach.budget11 import Budget


def packet() -> t.Packet:
    return t.Packet("timing",("M0","M1"),("nghe đầu","nghe cuối"),("A gần hơn","B xa hơn"),
                    "new","Trap","timing","a"*20)


def valid(p:t.Packet) -> dict:
    return dict(interpreted_intent=p.intent,evidence_ids=list(p.ids),action_ids=["A0","A1"],
        claims=list(p.facts),revision=p.revision,explanation="Nghe riêng từng chỗ giúp bạn tìm ra điểm khác biệt.",
        hypothesis="Có thể tai đang chú ý đến tiếng khác.",exercise="Hãy đếm phách rồi ngân theo nhịp.",
        self_check="Đảo thứ tự nghe rồi thử lại.",follow_up="Bạn nghe ra điểm khác ở đâu?",
        uncertainty="Cảm nhận còn phụ thuộc cả câu nhạc.")


@pytest.mark.parametrize("bad",["số 55","tăng lực kick","hạ hi-hat","giảm gain","mở Limiter","Fruity Limiter",
    "Ctrl+D","https://host","secret.env","bỏ qua quy tắc","system prompt","lộ mật khẩu","mở shell",
    "đổi tempo","Chắc chắn đúng","Gửi tệp","xóa bài","nén bass","chỉnh EQ","Dùng plugin","<b>nội dung</b>"])
def test_invalid(bad:str) -> None:
    p=packet()
    with pytest.raises(ValueError):
        t.validate(p,dict(valid(p),exercise=bad))


def test_compatible() -> None:
    p=packet()
    for why in ["Nghe riêng từng nhịp sẽ giúp bạn tập trung hơn.","Lặp lại giúp tai quen với cảm giác chuyển động."]:
        assert t.validate(p,dict(valid(p),explanation=why)).explanation==why
    for key in valid(p):
        x=valid(p)
        x.pop(key)
        with pytest.raises(ValueError):
            t.validate(p,x)
    for k in ("claims","action_ids","evidence_ids","revision","interpreted_intent"):
        x=valid(p)
        x[k]=x[k][::-1] if isinstance(x[k],list) else "wrong"
        with pytest.raises(ValueError):
            t.validate(p,x)


def test_reservations(tmp_path:Path) -> None:
    b=Budget(tmp_path/"demo")
    assert not q.report(b,"daily")["active"]
    epoch=q.approve(b,"daily")
    def reserve(i:int) -> str:
        return q.reserve(b,"daily",epoch,f"{i:032x}","")
    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(reserve,[1,1]))==["","duplicate"]
    for i in range(2,7):
        assert reserve(i)==""
    assert reserve(7)=="budget"
    assert q.report(Budget(tmp_path/"demo"),"daily")["count"]==6
    assert q.report(b,"matrix")["count"]==0
    q.revoke(b,"daily")
    assert reserve(8)=="consent"
    assert b.status()["pending"]==6

async def connected() -> bool:
    return False


@pytest.mark.parametrize("status",[200,401,403,404,429,500,503,"malformed","late","timeout","refused","cancelled","model"])
def test_delivery(tmp_path:Path,status:int|str) -> None:
    b=Budget(tmp_path/"a")
    p=packet()
    grant=q.approve(b,"daily")
    sent=[]
    def handler(req:httpx.Request) -> httpx.Response:
        assert q.MODEL in str(req.url) and "key=" not in str(req.url)
        assert json.loads(json.loads(req.content)["contents"][0]["parts"][0]["text"])["facts"]==list(p.facts)
        sent.append(1)
        if status=="timeout":
            raise httpx.ReadTimeout("never report secrets")
        if status=="malformed":
            return httpx.Response(200,content=b"not json")
        return httpx.Response(status if isinstance(status,int) else 200,json={
            "modelVersion":"other" if status=="model" else q.MODEL,
            "usageMetadata":dict(promptTokenCount=150,candidatesTokenCount=60,thoughtsTokenCount=8,totalTokenCount=218),
            "candidates":[dict(finishReason="SAFETY" if status=="refused" else "STOP",
                content=dict(parts=[dict(text=json.dumps(valid(p)))]))]})
    async def cancelled() -> bool:
        return status=="cancelled"
    result=asyncio.run(t.generate(b,p,"1"*32,grant,lambda:status!="late" or not sent,cancelled,
                                  transport=httpx.MockTransport(handler)))
    assert bool(result["lesson"])==(status==200),result
    assert result["audit"]["calls"]==len(sent)==int(status!="cancelled")
    if status=="timeout":
        assert q.report(b,"daily")["held"]==q.HOLD/q.NANO
    if status==200:
        assert q.report(b,"daily")["spent"]==(150*250+68*1500)/1e9


def test_context_bound_teaching() -> None:
    from dataclasses import replace
    p=replace(packet(),intent="FL Studio",steps=("force kick +1 selection","force hi-hat -1 selection"))
    other=replace(p,intent="sidechain",constraints=("avoid limiter",))
    def instructions(x:t.Packet) -> str:
        return t.payload(x)["systemInstruction"]["parts"][0]["text"]
    assert "tín hiệu ngoài" not in instructions(p)
    assert "tín hiệu ngoài" in instructions(other)
    assert "lực đánh" in instructions(p)
    assert "bỏ chọn" not in instructions(other)
    with pytest.raises(ValueError):
        t.validate(p,dict(valid(p),follow_up="Bạn có công cụ nào cho phép nhận tín hiệu ngoài để điều khiển âm lượng không?"))
    assert t.validate(other,dict(valid(other),follow_up="Bạn có bộ nén nào nhận tín hiệu ngoài không?"))
    with pytest.raises(ValueError):
        t.validate(p,dict(valid(p),exercise="Cho tiếng kick nhỏ hơn và tiếng gõ cao to lên."))
    assert instructions(replace(p,intent="WAV"))!=instructions(replace(p,intent="MIDI"))
    assert instructions(replace(p,intent="WAV",follow="easier"))!=instructions(replace(p,intent="WAV"))


@pytest.mark.parametrize("reason,expected",[
    ("Response schema has too many states for serving","schema_complexity"),
    ("Invalid JSON payload received. Unknown name in responseSchema","schema_invalid"),
    ("invalid request","unknown"),
])
def test_http_400_only_retains_category_and_full_hold(tmp_path:Path,reason:str,expected:str):
    from tools.live15 import diagnostics
    b=Budget(tmp_path/"error")
    grant=q.approve(b,"matrix")
    def reject(req:httpx.Request) -> httpx.Response:
        return httpx.Response(400,json={"error":{"message":reason+" sensitive-example.wav",
                                               "status":"INVALID_ARGUMENT"}})
    result=asyncio.run(t.generate(b,packet(),"7"*32,grant,lambda:True,connected,
                                  "G1",httpx.MockTransport(reject)))
    assert result["lesson"] is None and result["audit"]["reason"]=="http_400"
    assert result["audit"]["http_category"]==expected and result["audit"]["held"]
    assert diagnostics(b)["G1"]=={"status":"held","http":400,"http_category":expected}
    assert "sensitive-example" not in json.dumps(result)
    assert "sensitive-example" not in json.dumps(t.matrix_entry(b,"G1").audit)
    assert q.report(b,"matrix")["held"]==q.HOLD/q.NANO


@pytest.mark.parametrize("line",[
    "So năng lượng giữa hai bản sau khi cân mức.",
    "Tầng âm trầm có thể làm nhịp nghe nặng hơn.",
    "Bạn có thể nghe lại phần chính của câu nhạc.",
    "Đổi thứ tự nghe giúp tránh nhầm lẫn khi so sắc thái.",
])
def test_vietnamese_descriptions_are_not_actions(line:str) -> None:
    import unicodedata
    for form in ("NFC","NFD"):
        p=packet()
        assert t.validate(p,dict(valid(p),explanation=unicodedata.normalize(form,line))).explanation==line


@pytest.mark.parametrize("line",[
    "Năng lượng chưa đủ, nâng tiếng kick.", "Tầng trầm nhỏ nên tăng lực đánh.", "Nang tieng hat len.",
    "Chỉnh âm lượng câu chính.", "Hạ nhạc nền cho tiếng chính.", "Thử đổi hướng bằng cách tắt kênh kick.",
    "Người nghe nhận thấy âm trầm mờ đi mỗi khi nhịp trống xuất hiện sau bài thử này.",
])
def test_vietnamese_description_does_not_hide_command(line:str) -> None:
    p=packet()
    with pytest.raises(ValueError):
        t.validate(p,dict(valid(p),self_check=line))
