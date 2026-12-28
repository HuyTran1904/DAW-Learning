import json
import pytest
from fastapi import HTTPException
from api import memory13 as m
from tools import panel151


def test_self_report_not_mastery(tmp_path,monkeypatch):
    now=0
    monkeypatch.setattr(m.time,"time",lambda:now/1000)
    db=tmp_path/"test"
    cmd=m.Command13(owner="a"*64,action="start",skill="hook",practice="wav")
    def do(action,nonce=0):
        cmd.action=action
        cmd.nonce=f"{nonce:032x}"
        result=m.execute(db,cmd)
        cmd.token=result.book.token
        return result
    do("start")
    do("suggest")
    do("reflect")
    assert len(do("reflect").book.attempts)==1
    for i,(day,expected) in enumerate([(1,"new"),(2,"48h"),(7,"7d")],1):
        now=day*m.DAY
        r=do("reflect",i)
        assert r.book.attempts[-1].review==expected
        assert not r.plan.transfer and r.plan.independent==0
    assert not m.execute(db,m.Command13(owner="b"*64,action="read")).book.attempts
    do("stop")
    with pytest.raises(HTTPException):
        do("reflect",6)


def test_blind_versioned(tmp_path):
    for v in panel151.VERSIONS:
        rows=[[["voices","hats","hook"][i%3],str(i),"test"] for i in range(36)]
        (tmp_path/(v+".json")).write_text(json.dumps(rows))
    for folder in ("one","two"):
        panel151.export(tmp_path/folder,17)
        with pytest.raises(ValueError):
            panel151.grade(tmp_path/folder)
    assert (tmp_path/"one.private.json").read_bytes()==(tmp_path/"two.private.json").read_bytes()
    assert json.loads((tmp_path/"one.private.json").read_bytes())["versions"]==["15.0","15.0.1"]
    assert not list((tmp_path/"one").glob("*private*"))
