import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
from uuid import uuid4

import httpx
import pytest

from coach import budget11
from coach.budget11 import Budget, Settings
from coach.gemini11 import Action, Context, generate, URL

BAIT = "test-only-secret-DO-NOT-EXPOSE"


def reply(content: dict) -> httpx.Response:
    return httpx.Response(200, json={
        "modelVersion": "gemini-helium",
        "candidates": [{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(content)}]}}],
        "usageMetadata":{"promptTokenCount":100,"candidatesTokenCount":20,"thoughtsTokenCount":4,"totalTokenCount":124}
    })


@pytest.fixture
def ready(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY",BAIT)
    db=tmp_path/"private.db"
    s=Budget(db).status(Settings(provider="gemini",consent=True))
    return db, Action(id=str(uuid4()),epoch=s["epoch"])


def call(ready, handler, q="Check", **kw):
    return asyncio.run(generate(*ready,Context(question=q),transport=httpx.MockTransport(handler),**kw))


def test_boundary_and_replay(ready, caplog):
    def handler(req):
        assert req.headers["x-goog-api-key"]==BAIT and str(req.url)==URL+":generateContent"
        assert BAIT.encode() not in req.content
        data=json.loads(req.content)
        assert set(data)=={"contents","systemInstruction","generationConfig"}
        assert "clips" not in str(data)
        return reply({"connection":"ready"})
    audit,answer=call(ready,handler)
    assert answer and audit.status=="simulated" and audit.usd==.00033 and not audit.held
    assert BAIT not in caplog.text+audit.model_dump_json()
    assert call(ready,handler)[0].reason=="duplicate"
    assert Budget(ready[0]).status()["spent"]==.00033


@pytest.mark.parametrize("status",[401,403,404,429,500,503,307])
def test_no_retry_no_leak(ready,status,caplog):
    a,v=call(ready,lambda req:httpx.Response(status,text=BAIT))
    assert a.calls==1 and a.reason==f"http_{status}" and not v
    assert BAIT not in a.model_dump_json()+caplog.text


@pytest.mark.parametrize("question",[r"C:\work\demo.wav","data:audio/wav;base64,AAA",BAIT,"a"*36,"name@example.org"])
def test_private(ready,question):
    assert call(ready,lambda r:pytest.fail(),question)[0].reason=="privacy"


def test_no_key_and_bad_json(ready,monkeypatch):
    assert call(ready,lambda r:httpx.Response(200,text=BAIT))[0].reason=="invalid"
    monkeypatch.delenv("GEMINI_API_KEY")
    assert call(ready,lambda r:pytest.fail())[0].reason=="missing_key"


def test_late_and_cancel(ready):
    async def gone():
        return True
    assert call(ready,lambda r:pytest.fail(),disconnected=gone)[0].calls==0
    def late(req):
        Budget(ready[0]).status(Settings())
        return reply({"connection":"ready"})
    assert call(ready,late)[0].reason=="stale"


def test_timeout_persists(ready):
    def timeout(req):
        raise httpx.ReadTimeout(BAIT)
    a,_=call(ready,timeout)
    assert a.reason=="timeout" and a.held and Budget(ready[0]).status()["pending"]==1


def test_concurrent_reservations_and_new_month(ready,monkeypatch):
    db=ready[0]
    s=Budget(db).status(Settings(provider="gemini",limit=.035,consent=True))
    def attempt(i):
        return Budget(db).reserve(str(i),s["epoch"])
    with ThreadPoolExecutor(4) as pool:
        results=list(pool.map(attempt,range(8)))
    assert results.count("")==1 and results.count("budget")==7
    assert Budget(db).status()["warning"]
    monkeypatch.setattr(budget11,"period",lambda:"2099-02")
    assert not attempt(9)
    assert not Budget(db).reserve("live1","",True) == ""  # monthly cap still applies


def test_auto_cap_and_disabled(ready):
    db,action=ready
    assert asyncio.run(generate(db,action,Context(question="check"),auto=True))[0].calls==0
    assert [Budget(db).reserve(str(i),"",True) for i in range(4)]==["","","","test_limit"]
