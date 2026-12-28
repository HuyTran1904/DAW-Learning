"""Reconcile application, DOM, grant and cost before treating anything as live."""
import asyncio
from pathlib import Path
import httpx
from coach import quota15 as q,teacher15 as t
from coach.budget11 import Budget
from tools.live15 import receipt,rehearsal
from tests.test_teacher15 import packet,connected


def test_ledger_and_dom(tmp_path:Path,monkeypatch) -> None:
    b=Budget(tmp_path/"tmp")
    grant=q.approve(b,"matrix")
    uid="f"*32
    result=asyncio.run(t.generate(b,packet(),uid,grant,lambda:True,connected,
                                 "G1",httpx.MockTransport(rehearsal)))
    dom=dict(id=uid,displayed=True,remaining=5,digest=result["audit"]["digest"])
    assert receipt(b,"G1",dom,False)["status"]=="PASS"
    assert receipt(b,"G1",dom,True)["status"]=="FAIL"
    assert q.reserve(b,"matrix",grant,"e"*32,"G1")=="duplicate"
    assert q.reserve(b,"matrix",grant,uid,"G2")=="duplicate"
    for change in [dict(id="0"*32),dict(displayed=False),dict(remaining=6),dict(digest="other")]:
        assert receipt(b,"G1",{**dom,**change},False)["status"]=="FAIL"
    monkeypatch.setattr(q,"build",lambda:"new")
    assert receipt(b,"G1",dom,False)["status"]=="FAIL"
    assert q.reserve(b,"matrix",grant,"1"*32,"G2")=="consent"


def test_expiry_and_cancel(tmp_path:Path,monkeypatch) -> None:
    b=Budget(tmp_path/"tmp")
    grant=q.approve(b,"matrix")
    assert q.reserve(b,"daily",grant,"1"*32,"")=="consent"
    expire=q.report(b,"matrix")["expires"]
    monkeypatch.setattr(q.time,"time",lambda:expire)
    assert q.reserve(b,"matrix",grant,"2"*32,"G2")=="consent"
    assert not q.report(b,"matrix")["active"]
