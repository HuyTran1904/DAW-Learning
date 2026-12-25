from pathlib import Path
from api.coaching import Question,coach
from coach.tutor import LocalOllama
import pytest


def test_no_call_when_disabled(tmp_path:Path)->None:
    result=coach(Question(question="Hợp âm D9 gồm những nốt gì?",guided=True),root=tmp_path)
    assert result.inference.status=="off" and result.inference.calls==0


@pytest.mark.parametrize("fault",["empty","tag","bad","timeout","stale","partial"])
def test_never_label_unverified_as_ai(tmp_path:Path,monkeypatch:pytest.MonkeyPatch,fault:str)->None:
    # Exercise only the injected in-process client, even on an offline PC.
    # A global opt-out would skip the simulated mid-request source removal.
    monkeypatch.delenv("DAW_DISABLE_LOCAL_MODEL", raising=False)
    from coach import knowledge as kb
    q=Question(question="Hợp âm D9 gồm những nốt gì?",local=True,guided=True,device="cpu")
    class Broken(LocalOllama):
        def _request(self,path:str,body:dict|None=None)->dict:
            if path=="/api/show":return {"model_info":{"size":1}}
            if path=="/api/tags":return {"models":[{"name":q.model,"digest":"a"*64,"size":2}]}
            if path=="/api/ps":return {"models":[{"name":q.model,"size":2,"size_vram":0}]}
            if fault=="timeout":raise TimeoutError()
            if fault=="stale":kb.remove(sid,tmp_path)
            return {"model":"other" if fault=="tag" else q.model,"done":fault!="partial","eval_count":9,
                    "message":{"content":"" if fault=="empty" else '{"pick":"fake"}' if fault=="bad" else '{"pick":"predict"}'}}
    sid=coach(q.model_copy(update={"local":False}),root=tmp_path).sources[0].id.split(":")[0]
    result=coach(q,root=tmp_path,client=Broken(cpu_only=True))
    assert not result.model_id and result.inference.status=="fallback"
    if fault=="stale":
        assert not result.sources and not result.clips
    assert q.question not in result.inference.model_dump_json()
