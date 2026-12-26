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

def lesson_data():
    return dict(direct="EQ thay đổi âm sắc.",claims=[],action="Thử hạ trầm.",check="So cùng mức nghe.",
                limit="",hypothesis="",followup="")


def test_prompt():
    from coach.teaching11 import INSTRUCTION,VERSION
    assert VERSION and "Không tự nhận đã nghe file" in INSTRUCTION and "Giải thích" not in VERSION


@pytest.mark.parametrize("line",["Giảm đúng 3 dB", "Tôi đã nghe bản thu", "Xem https://x.vn", "Bạn đã thành thạo", "Bản này đạt 10 XP"])
def test_unsupported(line):
    from coach.teaching11 import verify, TeachingPlan
    data=lesson_data()
    data["direct"]=line
    with pytest.raises(ValueError):
        verify(Context(question="EQ"),TeachingPlan(**data))


def test_exact_evidence():
    from coach.teaching11 import verify,TeachingPlan
    context=Context(question="Đo",facts=["M0|A −8 dBFS từ 0 s đến 2 s"])
    data=lesson_data()
    data.update(limit="Chỉ ở đoạn đang đo",claims=[dict(text=context.facts[0][3:],kind="measured",evidence_ids=["M0"])])
    verify(context,TeachingPlan(**data))
    for key,value in (("kind","reference"),("text","A 8 dBFS từ 0 s đến 2 s"),("evidence_ids",["M7"])):
        with pytest.raises(ValueError):
            verify(context,TeachingPlan(**{**data,"claims":[{**data["claims"][0],key:value}]}))


def test_two_generated_explanations(ready,monkeypatch):
    from api import lesson11
    from api.coaching import coach,Question
    from coach import knowledge
    from types import SimpleNamespace
    from unittest.mock import AsyncMock
    root=ready[0].parent/"kb"
    knowledge.build(root)
    q=Question(question="EQ là gì?",guided=True,cloud=ready[1])
    version=knowledge.active(root)
    a=coach(q,root=root)
    monkeypatch.setattr(knowledge,"DEFAULT",root)
    monkeypatch.setattr(knowledge,"active",lambda *args:version)
    before=a.model_dump(exclude={"lesson11","cloud","mode"})
    for text in ("Nghe tiếng đàn trước.","So tiếng hát và đàn."):
        data=lesson_data()
        data["direct"]=text
        async def simulate(*args,**kwargs):
            return await generate(*args,**kwargs,transport=httpx.MockTransport(lambda r:reply(data)))
        monkeypatch.setattr(lesson11,"generate",simulate)
        q.cloud=Action(id=str(uuid4()),epoch=ready[1].epoch)
        a=asyncio.run(lesson11.augment(SimpleNamespace(is_disconnected=AsyncMock(return_value=False)),q,a,ready[0]))
        assert a.cloud.status=="simulated" and a.lesson11.direct==text, a.cloud.reason
        assert before==a.model_dump(exclude={"lesson11","cloud","mode"})

@pytest.mark.parametrize("kind,bad",[("voices",12),("hats",-1),("hook",240)])
def test_study_cloud_uses_verified_metric_only(ready,kind,bad,monkeypatch):
    from fastapi.testclient import TestClient
    from api.main import create_app
    from api import review11
    from tests.test_rubric75 import example
    db,action=ready
    client=TestClient(create_app(db),base_url="http://127.0.0.1",headers={"x-classroom":"1"})
    a,b=example(kind,bad),example(kind)
    url=f"/api/v1/studies/{kind}?size={len(a)}"
    original=client.post(url,content=a+b).json()

    async def simulate(*args,**kwargs):
        def handle(req):
            value=json.loads(json.loads(req.content)["contents"][0]["parts"][0]["text"])
            assert "clips" not in value and "regions" not in value
            assert value["revision"]==original["revision"]
            assert len(value["facts"])==1
            metric=value["facts"][0].split("|")[1]
            assert original["priority"] in metric
            data=lesson_data()
            data.update(limit="Chỉ đo vị trí đã chọn.",claims=[dict(kind="measured",text=metric,evidence_ids=["M0"])])
            return reply(data)
        return await generate(*args,**kwargs,transport=httpx.MockTransport(handle))
    monkeypatch.setattr(review11,"generate",simulate)
    headers={"x-coach-action":action.model_dump_json()}
    why=url+"&why=true&selected="+original["priority"]+"&revision="+original["revision"]
    assert client.post(why.replace(f"size={len(a)}",f"size={len(b)}"),content=b+a,headers=headers).status_code==409
    report=client.post(why,content=a+b,headers=headers).json()
    assert report["cloud"]["status"]=="simulated",report["cloud"]
    assert report["findings"]==original["findings"] and report["regions"]==original["regions"]


def test_cancel_during_inference_keeps_reservation(ready):
    checks=0
    closed=False
    async def disconnect():
        nonlocal checks
        checks+=1
        return checks>1
    async def wait(request):
        nonlocal closed
        try:
            await asyncio.sleep(5)
        finally:
            closed=True
        return reply({"connection":"ready"})
    a,v=call(ready,wait,disconnected=disconnect)
    assert not v and closed and a.reason=="cancelled" and a.held and a.elapsed_ms<3000


@pytest.mark.parametrize("text",["C%3A%5Cmusic%5Ctake.wav", "me%40test.com", "notes/project.txt", "https%3A%2F%2Fexample.com"])
def test_encoded_paths(ready,text):
    assert call(ready,lambda r:pytest.fail(),text)[0].reason=="privacy"


def test_bad_usage_and_model(ready):
    def wrong(r):
        data=json.loads(reply({"connection":"ready"}).content)
        data["usageMetadata"]["totalTokenCount"]=120
        return httpx.Response(200,json=data)
    audit,value=call(ready,wrong)
    assert value is None and audit.held and audit.reason=="unverified"


def test_ai_coach_wav_does_not_send_samples(ready,monkeypatch):
    from io import BytesIO
    import numpy as np
    import soundfile as sf
    from urllib.parse import quote
    from fastapi.testclient import TestClient
    from api import lesson11
    from api.main import create_app
    from api.coaching import Question
    from coach import knowledge as kb
    db,action=ready
    kb.prepare()
    client=TestClient(create_app(db),base_url="http://127.0.0.1",headers={"x-classroom":"1"})
    audio=BytesIO()
    sf.write(audio,.1*np.sin(np.arange(96000)*np.pi/4),48000,format="WAV")
    raw=audio.getvalue()
    def post(q):
        return client.post("/api/v1/mix-coach?size="+str(len(raw)),content=raw,
                           headers={"x-question":quote(q.model_dump_json())}).json()
    q=Question(question="Đo đỉnh phổ của tôi",daw="FL Studio",guided=True)
    baseline=post(q)
    async def simulate(*args,**kwargs):
        def handler(req):
            value=json.loads(json.loads(req.content)["contents"][0]["parts"][0]["text"])
            fact=value["facts"][0]
            assert "6000.0 Hz" in fact
            assert not any(k in str(value) for k in ("clips","waveform","samples","base64","UklGR"))
            data=lesson_data()
            data.update(limit="Chỉ xét đoạn đo.",claims=[dict(kind="measured",text=fact[3:],evidence_ids=["M0"])])
            return reply(data)
        return await generate(*args,**kwargs,transport=httpx.MockTransport(handler))
    monkeypatch.setattr(lesson11,"generate",simulate)
    r=post(q.model_copy(update={"cloud":action}))
    assert r["cloud"]["status"]=="simulated",r["cloud"]
    assert r["observations"]==baseline["observations"] and r["conversation"]==baseline["conversation"]
