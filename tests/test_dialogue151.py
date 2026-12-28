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
