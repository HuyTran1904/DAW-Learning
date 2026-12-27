"""Negative controls for offline reconciliation. No keys, network or personal ledger."""
import json
from pathlib import Path
import pytest
from tools.accept12 import validate
from tools.eval12 import dataset


def test_split():
    cases=dataset("confirm12")
    assert len(cases)==len({q for _,_,q in cases})==120
    assert [sum(min(2,len(groups))==n for _,groups,_ in cases) for n in range(3)]==[30,60,30]


@pytest.mark.parametrize("field",["mock","stale","cost","model","sources","trace","coverage","usage","preflight","dom","duplicate"])
def test_edited_copy_cannot_pass(field):
    # Local negative controls derived from the published, sanitized L3 audit.
    report=json.loads((Path(__file__).parents[1]/"docs/v12/acceptance.json").read_bytes())
    c=next(r for r in report["live"]["cases"] if r["case"]=="L3")
    i,o,t=c["tokens"]
    ledger=dict(name="L3",at=c["time"],inputs=i,outputs=o,thoughts=t,
                cost=c["nano_usd"],auto=1,id=c["request_id"],state="measured")
    audit=dict(c,requested=c["model"],received=c["model"],reason="",applied=c["fields"],
               input_tokens=i,output_tokens=o,thoughts=t,usd=c["nano_usd"]/10**9)
    row=dict(c,mode="live",status="PASS",id=ledger["id"],audit=audit)
    mock=dict(row,mode="mock",audit=dict(audit,provider="mock",request_id="offline"))
    def check():
        return validate("L3",row,mock,ledger,c["build"])
    assert check()["status"]=="applied"
    if field=="mock": row["mode"]="mock"
    if field=="stale": audit["revision"]="0"*20
    if field=="cost": ledger["cost"]+=1
    if field=="model": audit["received"]="unknown"
    if field=="sources": row["used"]=["S0","S0"]
    if field=="trace": row["trace"][0]["next"]="finish"
    if field=="coverage": row["trace"][-1]["covered"]=1
    if field=="usage": audit["thoughts"]=1
    if field=="preflight": mock["digest"]="0"*64
    if field=="dom": row["dom"]=False
    if field=="duplicate": audit["calls"]=2
    with pytest.raises(ValueError):
        check()
