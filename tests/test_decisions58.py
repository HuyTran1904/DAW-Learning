from pathlib import Path

import pytest
from pydantic import ValidationError
from coach.decisions58 import Decision,interpret,verify
from api.coaching import Question,coach
from api.turn36 import Conversation,Composition
from coach.tutor import LocalOllama
from tools.bench58 import cases

OLD=Composition(key="D",mode="minor",bars=4,tempo=88,style="R&B")
STATE=Conversation(subject="compose",composition=OLD)
PRIOR=OLD.model_dump()


def test_verified_operations() -> None:
    text="Đổi từ Rê thứ sang Mi thứ và tăng 5 BPM"
    r=interpret(text,PRIOR)
    assert verify(text,PRIOR,r,r)=="change"
    assert {o.field:(o.source,o.target) for o in r.operations}=={"key":("D","E"),"mode":("minor","minor"),"tempo":(88,93)}
    assert r.preserve==["bars","style"]
    with pytest.raises(ValidationError):
        Decision.model_validate(dict(r.model_dump(),command="anything"))
    with pytest.raises(ValueError):
        verify(text,PRIOR,r.model_copy(update={"operations":[]}),r)
    with pytest.raises(ValueError):
        verify(text,PRIOR,r.model_copy(update={"preserve":[]}),r)


def test_coverage() -> None:
    assert len(cases())==40


@pytest.mark.parametrize("case",["applied","rejected","invalid","private","timeout","cancelled"])
def test_routing_boundary(tmp_path: Path,case: str,monkeypatch: pytest.MonkeyPatch) -> None:
    client=LocalOllama(cpu_only=True)
    text="Vòng này em nghe được chứ?"
    calls=[]
    if case=="private":
        text+=" C:\\mine\\take.wav"
    def post(path: str,body: dict) -> dict:
        if path=="/api/show":
            return {"model_info":{"local":True}}
        calls.append(body)
        if case=="timeout":
            raise TimeoutError
        if case=="cancelled":
            client.cancel()
        result=interpret(text,PRIOR).model_copy(update={"action":"listen","evidence":"irrelevant" if case=="rejected" else text})
        return {"message":{"content":result.model_dump_json() if case!="invalid" else "oops"},"done":True}
    monkeypatch.setattr(client,"_post",post)
    a=coach(Question(question=text,local=True,conversation=STATE),root=tmp_path,client=client)
    assert len(calls)==int(case!="private")
    if case=="applied":
        assert a.routing=="applied" and a.model_id and a.clips and a.conversation==STATE
    else:
        assert not a.model_id and not a.clips
        if case!="private":
            assert a.fallback


def test_cross_domain_proposals_cannot_trigger_playback() -> None:
    for text in ("Đừng phát vòng", "Bật lại vòng của file kia", "Đổi 95 BPM", "Cách mở Piano roll"):
        rule=interpret(text,PRIOR)
        with pytest.raises(ValueError):
            verify(text,PRIOR,rule.model_copy(update={"action":"listen"}),rule)

def test_clear_request_is_now_offline(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    def no_call(*args: object) -> None:
        pytest.fail("clear playback needs no local generation")
    monkeypatch.setattr(LocalOllama,"_post",no_call)
    a=coach(Question(question="Phát lại vòng vừa rồi được chứ?",local=True,conversation=STATE),root=tmp_path)
    assert a.routing=="offline" and not a.model_id and a.clips and a.conversation==STATE
