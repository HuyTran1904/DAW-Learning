"""Capture actual serialized study packets in an isolated in-process HTTP transport."""
import json
import httpx
from tests.test_packets15 import draft, http
from tools.live15 import rehearsal

ROOT="/api/v1/teacher15"


def test_three(http,monkeypatch):
    received=[]
    def capture(req):
        received.append(json.loads(json.loads(req.content)["contents"][0]["parts"][0]["text"]))
        return rehearsal(req)
    monkeypatch.setattr(http.app.state,"mock15",httpx.MockTransport(capture),raising=False)
    http.headers["x-study15"]="a"*32
    ticket=draft(http,"Cho kick mạnh hơn và hat nhẹ hơn, giữ nhịp",genre="Trap",level="basic")
    epoch=http.post(ROOT+"/grant",json=dict(scope="daily",operation="approve")).json()["epoch"]
    first=ticket["preview"]
    for i,choice in enumerate(("","second","masked")):
        if i:
            ticket=http.post(ROOT+"/follow",json=dict(id=ticket["id"],choice=choice)).json()
        body=dict(id=ticket["id"],epoch=epoch)
        assert http.post(ROOT+"/send",json=body,headers={"x-study15":"b"*32}).status_code==409
        reply=http.post(ROOT+"/send",json=body).json()
        assert reply["lesson"] and reply["audit"]["calls"]==1
        assert received[i]==ticket["preview"]
        for key in ("level","goal","revision","style","constraints","ids","facts","steps"):
            assert received[i][key]==first[key]
        assert http.post(ROOT+"/send",json=body).status_code==409
    assert len(received)==3
    assert received[2]["taught"]==["initial","second"]
    assert received[2]["focus"]=="hi-hat" and received[2]["tried"]==["solo hi-hat"]
    assert received[2]["reported"]==["unclear","masked in mix"]
    assert "Cho kick" not in json.dumps(received,ensure_ascii=False)
    assert http.get(ROOT).json()["count"]==3
    assert http.post(ROOT+"/follow",json={"id":ticket["id"]}).status_code==409


def test_invalidate(http,monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY",raising=False)
    http.headers["x-study15"]="1"*32
    def start():
        return {"id":draft(http,"Tăng lực kick")["id"]}
    old=start()
    new=start()
    assert http.post(ROOT+"/follow",json=old).status_code==409
    assert http.post(ROOT+"/follow",json=dict(new,choice="second")).status_code==409
    assert http.post(ROOT+"/follow",json=dict(new,choice="masked",focus="kick")).status_code==422
    assert http.post(ROOT+"/send",json=dict(new,epoch="1"*32)).json()["audit"]["reason"]=="missing_key"
    stale=start()
    http.post(ROOT+"/close",json=stale)
    assert http.post(ROOT+"/follow",json=stale).status_code==409
    stale=start()
    http.app.state.tickets15[stale["id"]].expires=0
    assert http.post(ROOT+"/follow",json=stale).status_code==409
    stale=start()
    http.post(ROOT+"/grant",json=dict(scope="daily",operation="stop"))
    assert http.post(ROOT+"/follow",json=stale).status_code==409
    assert not http.get(ROOT).json()["count"]


def test_revoked_and_late(http,monkeypatch):
    from coach import knowledge
    t=draft(http,"Giảm velocity hi-hat")
    with monkeypatch.context() as patch:
        patch.setattr(knowledge,"lookup",lambda *args:("",[]))
        assert http.post(ROOT+"/follow",json={"id":t["id"]}).status_code==409
    def after_close(req):
        http.app.state.sessions15.clear()
        return rehearsal(req)
    monkeypatch.setattr(http.app.state,"mock15",httpx.MockTransport(after_close),raising=False)
    g=http.post(ROOT+"/grant",json=dict(scope="daily",operation="approve")).json()
    answer=http.post(ROOT+"/send",json={"epoch":g["epoch"],"id":t["id"]}).json()
    assert not answer["lesson"] and answer["audit"]["reason"]=="stale"
    assert http.get(ROOT).json()["count"]==1

import pytest
from tests.test_review150 import ask


@pytest.mark.parametrize("modes",["typed typed","button typed","typed button","button button"])
def test_same_facts_while_switching(http,monkeypatch,modes,tmp_path):
    from coach.budget11 import Budget
    monkeypatch.setattr(http.app.state,"quota15",Budget(tmp_path/"simulation"),raising=False)
    received=[]
    def capture(req):
        received.append(json.loads(json.loads(req.content)["contents"][0]["parts"][0]["text"]))
        return rehearsal(req)
    monkeypatch.setattr(http.app.state,"mock15",httpx.MockTransport(capture),raising=False)
    monkeypatch.setitem(http.headers,"x-study15","d"*32)
    epoch=http.post(ROOT+"/grant",json=dict(scope="daily",operation="approve")).json()["epoch"]
    a=ask(http,"Cho kick mạnh hơn và hi-hat nhẹ hơn, giữ snare, giữ nguyên nhịp.")
    ticket=a["teacher15"]
    for i,mode in enumerate(["initial",*modes.split()]):
        if mode=="typed":
            a=ask(http,"Cái sau em vẫn chưa nghe ra" if i==1 else "Em đã solo rồi, nghe chung vẫn bị chìm",a)
            ticket=a["teacher15"]
            if i==2:
                assert "solo" not in a["next_action"].lower() and "hi-hat" in a["next_action"]
        if mode=="button":
            ticket=http.post(ROOT+"/follow",json=dict(id=ticket["id"],choice="second" if i==1 else "masked")).json()
        assert len(received)==i
        reply=http.post(ROOT+"/send",json=dict(id=ticket["id"],epoch=epoch)).json()
        assert reply["lesson"] and received[-1]==ticket["preview"], (i,reply["audit"]["reason"])
        assert reply["audit"]["id"]==ticket["id"]
    assert http.get(ROOT).json()["count"]==3
    first,mid,last=received
    assert mid["focus"]==last["focus"]=="hi-hat"
    assert last["reported"]==["unclear","masked in mix"] and last["tried"]==["solo hi-hat"]
    assert last["taught"]==["initial","second"]
    for k in ("revision","steps","facts","constraints","goal"):
        assert first[k]==mid[k]==last[k]
    assert "keep force snare" in last["constraints"] and "keep tempo loop" in last["constraints"]


def test_typed_invalidated(http,monkeypatch):
    from urllib.parse import quote
    monkeypatch.setitem(http.headers,"x-study15","e"*32)
    line="Cái sau em vẫn chưa nghe ra"
    assert not ask(http,line)["teacher15"]
    a=ask(http,"Cho kick mạnh hơn, hi-hat nhẹ hơn")
    a["conversation"]["drum_moves"][1]["target"]="clap"
    b=ask(http,line,a)
    assert b["teacher15"]["preview"]["focus"]=="hi-hat"
    assert "clap" not in b["next_action"].lower()
    with monkeypatch.context() as m:
        m.setitem(http.headers,"x-study15","f"*32)
        assert not ask(http,"Đã solo rồi, nghe chung vẫn bị chìm",b)["teacher15"]
    body={"question":"Đã solo rồi, nghe chung vẫn bị chìm","conversation":b["conversation"],"daw":"FL Studio",
          "guided":True,"goal":"Đổi mục tiêu"}
    assert not http.post("/api/v1/mix-coach?size=0",headers={"x-question":quote(json.dumps(body)),
        "x-teacher15":"preview"}).json()["teacher15"]
    assert http.post(ROOT+"/follow",json=dict(id=b["teacher15"]["id"])).status_code==409
    assert not ask(http,"Thôi, bỏ hết",b)["teacher15"]
    assert not ask(http,"Đã solo rồi, nghe chung vẫn bị chìm",b)["teacher15"]

def test_gain_gate_returns_local_card_and_no_unverified_text(http,monkeypatch,tmp_path):
    from coach.budget11 import Budget
    from coach.inspection14 import revision
    from tests.test_focus15 import render
    import numpy as np
    monkeypatch.setattr(http.app.state,"quota15",Budget(tmp_path/"simulation"),raising=False)
    def fabricated(req):
        answer=rehearsal(req).json()
        part=answer["candidates"][0]["content"]["parts"][0]
        part["text"]=json.dumps(dict(json.loads(part["text"]),exercise="Thử nghe tiếng đàn mới trong đoạn này."))
        return httpx.Response(200,json=answer)
    monkeypatch.setattr(http.app.state,"mock15",httpx.MockTransport(fabricated),raising=False)
    x=.35*np.sin(2*np.pi*550*np.arange(48000)/48000)
    a,b=render(x),render(x*.5)
    data=http.post("/api/v1/inspect14",params=dict(ext="wav",size=len(a),expected=revision(a),aligned=True),
                   content=a+b,headers={"x-teacher15":"preview"}).json()
    assert "đảo" in data["card"]["action"].lower()
    t=data["teacher15"]
    e=http.post(ROOT+"/grant",json=dict(scope="daily",operation="approve")).json()["epoch"]
    response=http.post(ROOT+"/send",json=dict(id=t["id"],epoch=e)).json()
    assert response["audit"]["calls"]==1 and response["audit"]["gate"]=="scope"
    assert response["lesson"] is None and "tiếng đàn" not in json.dumps(response,ensure_ascii=False)

def test_gain_rehearsal_scope_in_a_single_session(http,monkeypatch,tmp_path):
    from coach.budget11 import Budget
    from coach.inspection14 import revision
    from tests.test_focus15 import render
    import numpy as np
    monkeypatch.setattr(http.app.state,"quota15",Budget(tmp_path/"mock"),raising=False)
    monkeypatch.setattr(http.app.state,"mock15",httpx.MockTransport(rehearsal),raising=False)
    x=.34*np.sin(2*np.pi*405*np.arange(48000)/48000)
    a,b=render(x),render(x*.5)
    t=http.post("/api/v1/inspect14",params=dict(ext="wav",size=len(a),expected=revision(a),aligned=True),
                content=a+b,headers={"x-teacher15":"preview"}).json()["teacher15"]
    epoch=http.post(ROOT+"/grant",json=dict(scope="daily",operation="approve")).json()["epoch"]
    first=t["preview"]
    rev=first["revision"]
    seen=set()
    exercises=set()
    for choice in ("","easier","reversed"):
        if choice:
            t=http.post(ROOT+"/follow",json=dict(id=t["id"],choice=choice)).json()
        assert t["preview"]["revision"]==rev and t["preview"]["basis"]=="gain"
        response=http.post(ROOT+"/send",json=dict(id=t["id"],epoch=epoch)).json()
        assert response["lesson"] and response["audit"]["calls"]==1, (choice,response["audit"].get("gate"))
        for key in ("intent","facts","ids","steps","actions","constraints","level","style","goal"):
            assert t["preview"][key]==first[key]
        if choice=="easier":
            assert t["preview"]["reported"]==["needs simpler example"]
            assert t["preview"]["taught"]==["initial"]
            assert len(response["lesson"]["explanation"].split())<=16
        assert response["lesson"]["exercise"] not in exercises
        exercises.add(response["lesson"]["exercise"])
        seen.add(response["lesson"]["explanation"])
    assert len(seen)==3 and http.get(ROOT).json()["count"]==3
