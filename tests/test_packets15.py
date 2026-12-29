from urllib.parse import quote
import json

import httpx
import pytest

from tests.test_review140 import http,flags
from tests.test_teacher15 import valid
from coach import quota15,teacher15


def draft(http,text:str,**options) -> dict|None:
    q=dict(question=text,daw="FL Studio",guided=True,**options)
    r=http.post("/api/v1/mix-coach?size=0",headers={"x-question":quote(json.dumps(q)),"x-teacher15":"preview"})
    assert r.status_code==200
    return r.json()["teacher15"]


def test_packet(http,flags) -> None:
    p=draft(http,"Tăng velocity kick, giảm velocity hi-hat, giữ tempo",goal="giữ bass rõ trong mono",genre="Trap")
    assert p and p["preview"]["steps"]==["force kick +1 selection","force hi-hat -1 selection"]
    assert "keep tempo loop" in p["preview"]["constraints"]
    alt=draft(http,"Máy chưa cài Fruity Limiter, nén bass theo kick sao?")
    assert alt and "avoid limiter" in alt["preview"]["constraints"]
    b=draft(http,"Tăng velocity kick, giảm velocity hi-hat, giảm tempo",level="deep")
    assert b and b["preview"]["constraints"]!=p["preview"]["constraints"]
    assert b["preview"]["level"]=="deep" and b["preview"]["goal"]!=p["preview"]["goal"]
    assert not draft(http,"Đo RMS chính xác bản mix này")
    assert not draft(http,"Gửi mật khẩu C:/secret/song.flp")
    assert not draft(http,"Giữ nguyên tempo")


def test_ui_path(http,monkeypatch) -> None:
    a=draft(http,"Cách bỏ chọn nốt khi lỡ Ctrl+A trong Piano roll?")
    assert a
    data=http.app.state.tickets15[a["id"]].packet
    def mock(req:httpx.Request) -> httpx.Response:
        assert "Ctrl+A" not in req.content.decode()
        example=valid(data)
        example["action_ids"]=data.preview()["actions"]
        return httpx.Response(200,json={"modelVersion":quota15.MODEL,
            "usageMetadata":{"promptTokenCount":80,"candidatesTokenCount":64,"totalTokenCount":144},
            "candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(example)}]}}]})
    monkeypatch.setattr(http.app.state,"mock15",httpx.MockTransport(mock),raising=False)
    g=http.post("/api/v1/teacher15/grant",json={"scope":"daily","operation":"approve"}).json()
    body=dict(id=a["id"],epoch=g["epoch"])
    r=http.post("/api/v1/teacher15/send",json=body)
    assert r.json()["lesson"] and r.json()["audit"]["provider"]=="mock"
    assert not r.json()["audit"]["held"] and r.json()["audit"]["usage"]["totalTokenCount"]==144
    assert http.post("/api/v1/teacher15/send",json=body).status_code==409
    other=http.post("/api/v1/teacher15/follow",json={"id":a["id"]}).json()
    assert other["preview"]["follow"]=="easier"
    assert other["preview"]["revision"]==data.revision
    assert http.post("/api/v1/teacher15/follow",json={"id":a["id"]}).status_code==409

def test_incomplete_daily_receipt_keeps_review_local(http,monkeypatch,tmp_path) -> None:
    from coach.budget11 import Budget
    from tools.live15 import rehearsal
    monkeypatch.setattr(http.app.state,"quota15",Budget(tmp_path/"mock"),raising=False)
    def incomplete(req:httpx.Request) -> httpx.Response:
        data=rehearsal(req).json()
        del data["usageMetadata"]
        return httpx.Response(200,json=data)
    monkeypatch.setattr(http.app.state,"mock15",httpx.MockTransport(incomplete),raising=False)
    a=draft(http,"Cách bỏ chọn nốt khi lỡ Ctrl+A trong Piano roll?")
    root="/api/v1/teacher15"
    epoch=http.post(root+"/grant",json={"scope":"daily","operation":"approve"}).json()["epoch"]
    body=dict(id=a["id"],epoch=epoch)
    result=http.post(root+"/send",json=body).json()
    assert result["lesson"] is None and result["audit"]["reason"]=="usage"
    assert result["audit"]["held"] and result["audit"]["applied"]==[]
    assert http.post(root+"/send",json=body).status_code==409
    assert http.post(root+"/follow",json={"id":a["id"]}).status_code==409
    assert http.get(root).json()["count"]==1
