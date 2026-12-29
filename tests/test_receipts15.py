"""Reconcile application, DOM, grant and cost before treating anything as live."""
import asyncio
from pathlib import Path
import httpx
import pytest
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


def test_matrix_window_only_shortens_across_builds(tmp_path:Path,monkeypatch) -> None:
    b=Budget(tmp_path/"copy")
    now=int(q.time.time())
    monkeypatch.setattr(q.time,"time",lambda:now)
    monkeypatch.setenv("DAW_MATRIX15_UNTIL",str(now+200000))
    first=q.approve(b,"matrix")
    assert q.report(b,"matrix")["expires"]==now+86400
    monkeypatch.setenv("DAW_MATRIX15_UNTIL",str(now+600))
    assert q.approve(b,"matrix")==first
    assert q.report(b,"matrix")["expires"]==now+600
    q.approve(b,"daily")
    assert q.report(b,"daily")["expires"]==now+86400
    monkeypatch.setattr(q,"build",lambda:"fix")
    second=q.approve(b,"matrix")
    assert second!=first and q.report(b,"matrix")["expires"]==now+600
    monkeypatch.setattr(q.time,"time",lambda:now+600)
    assert q.reserve(b,"matrix",second,"1"*32,"G5")=="consent"
    with pytest.raises(ValueError):
        q.approve(b,"matrix")


def test_revised_contract_requires_new_grant_and_combines_spend(tmp_path:Path,monkeypatch) -> None:
    b=Budget(tmp_path/"copy")
    old=q.approve(b,"matrix")
    assert q.reserve(b,"matrix",old,"1"*32,"G1")==""
    monkeypatch.setattr(q,"VERSION","second-contract")
    monkeypatch.setattr(q,"build",lambda:"new-build")
    assert q.reserve(b,"matrix",old,"2"*32,"G1")=="consent"
    assert not q.report(b,"matrix")["active"]
    fresh=q.approve(b,"matrix")
    assert fresh!=old
    assert not q.report(b,"matrix")["cases"]
    assert q.reserve(b,"matrix",fresh,"2"*32,"G1")==""
    state=q.report(b,"matrix")
    assert state["count"]==1 and state["cases"]==["G1"]
    assert state["held"]==2*q.HOLD/q.NANO and state["remaining"]==5
    assert q.reserve(b,"matrix",fresh,"3"*32,"G1")=="duplicate"
