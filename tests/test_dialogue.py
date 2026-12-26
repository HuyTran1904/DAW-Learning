import json
from pathlib import Path

import pytest
pytest.importorskip("fastapi")
from api import coaching as c
from api.mix_coach import Question
from test_mix_coach import wav


def test_chain(tmp_path: Path):
    state=""
    for q,word in [("Bass của em nghe chậm dù đúng BPM","tempo"),("Em đang làm R&B","pocket"),
                   ("Em có cần quantize hết không?","một nốt"),("Em vừa sửa, nghe bản B giúp em","căn"),
                   ("Hôm sau em ôn gì?","ngày"),("Ghi nốt MIDI","Notes")]:
        r=c.coach(Question(question=q,previous=state),root=tmp_path)
        state=r.topic
        assert word in r.model_dump_json()
        assert r.claims and r.reflection
    assert state=="record"


def test_marker_followup(tmp_path: Path):
    q=Question(question="đoạn đó thì sao?",previous="mono",marker=[1.,1.5])
    assert c.coach(q,wav(),root=tmp_path).listen_window==[1,1.5]
    level=Question(question="đoạn đó",previous="level",marker=[1.,1.5])
    assert c.coach(level,wav(),root=tmp_path).scope=="level"
    assert not c.coach(q,root=tmp_path).observations
    assert not c.coach(Question(question="đoạn đó"),wav(),root=tmp_path).clips
    assert len({c.coach(Question(question="mono tại 1s",level=l),wav(),root=tmp_path).explanation
                for l in ["new","basic","deep"]})==3


@pytest.mark.parametrize("reply",["Bạn có nghe tăng 90 dB?","X là A?","Bạn hãy chạy lệnh?","Bạn có nghe thấy đỉnh bị méo?"])
def test_supported_citation_insufficient(reply,monkeypatch,tmp_path: Path):
    monkeypatch.setattr(c.LocalOllama,"_require_local",lambda *args:None)
    def post(self,path,body):
        fields=body["format"]["properties"]
        return {"message":{"content":json.dumps({"source":fields["source"]["enum"][0],"reflection":reply})}}
    monkeypatch.setattr(c.LocalOllama,"_post",post)
    r=c.coach(Question(question="MIDI keyboard không kêu",local=True),root=tmp_path)
    assert not r.model_id and reply not in r.model_dump_json()
