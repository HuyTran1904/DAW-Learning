"""Compare local pre-generation packets with the recorded live run. Never invoke a provider."""
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest

from api.main import create_app
from coach import knowledge as kb
from coach.gemini11 import Context
from tools.live12 import QUESTIONS,fixtures
from tools.eval12 import dataset


class AtBoundary(Exception):
    pass


class Inspect:
    def __init__(self,case: str):
        self.case=case
        self.digest=""

    def options(self,context: Context,epoch: str) -> dict:
        self.digest=sha256(context.model_dump_json().encode()).hexdigest()
        raise AtBoundary()


@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY",raising=False)
    monkeypatch.delenv("DAW_GEMINI_LIVE",raising=False)
    root=tmp_path/"kb"
    kb.build(root)
    monkeypatch.setattr(kb,"DEFAULT",root)
    from api import coaching
    original=coaching.coach
    monkeypatch.setattr(coaching,"coach",lambda *args,**kwargs:original(*args,**kwargs,root=root))
    with TestClient(create_app(tmp_path/"test.db"),base_url="http://127.0.0.1",headers={"x-classroom":"1"}) as http:
        yield http


def post(client,text,cloud=None):
    q=dict(question=text,daw="FL Studio",guided=True,rerank=False,cloud=cloud)
    return client.post("/api/v1/mix-coach?size=0",headers={"x-question":quote(json.dumps(q))})


@pytest.mark.parametrize("case",["L1","L2","L3"])
def test_packet_fingerprint(client,case,tmp_path,monkeypatch):
    for flag in ["DAW_AGENT12","DAW_GRAPH12"]:
        monkeypatch.setenv(flag,"1" if case=="L3" else "0")
    receipts=json.loads((Path(__file__).parents[1]/"docs/v12/acceptance.json").read_bytes())["live"]["cases"]
    before=next(r for r in receipts if r["case"]==case)
    inspect=Inspect(case)
    client.app.state.trial12=inspect
    action={"id":str(uuid4()),"epoch":"0"*32}
    if case=="L2":
        fixtures(tmp_path)
        a,b=[(tmp_path/(name+".mid")).read_bytes() for name in "AB"]
    with pytest.raises(AtBoundary):
        if case=="L2":
            client.post(f"/api/v1/studies/hats?size={len(a)}",content=a+b,
                        headers={"x-coach-action":json.dumps(action)})
        else:
            post(client,QUESTIONS[case],action)
    assert inspect.digest==before["digest"]


def test_instrument_and_multi_issue(client,monkeypatch):
    monkeypatch.setenv("DAW_GRAPH12","1")
    monkeypatch.setenv("DAW_AGENT12","1")
    for prompt in ["Giảm swing của shaker", "Tạo bản sao Playlist rồi chỉnh swing cho shaker"]:
        result=post(client,prompt).json()
        assert "shaker" in result["summary"] and "hi-hat" not in result["summary"].lower()
    result=post(client,"Tín hiệu kích của guitar trong sidechain đi đâu?").json()
    assert "Nén sidechain" in result["summary"] and "Ví dụ" in result["next_action"]


def test_full_route(client,monkeypatch):
    for flag in ["DAW_AGENT12","DAW_GRAPH12"]:
        monkeypatch.setenv(flag,"1")
    for case,labels,text in dataset("confirm12")+dataset("scope12"):
        r=post(client,text)
        assert r.status_code==200,case
        data=r.json()
        ids=[s["id"].split(":")[0] for s in data["sources"]]
        assert not data["cloud"] and not data["lesson11"],case
        if labels:
            assert data["trace12"][-1]["next"]=="finish",case
            assert all(g.intersection(ids) for g in labels),case
        else:
            assert not ids and not data["trace12"] and not data["clips"],case
            assert data["next_action"] and data["verify"],case
