from pathlib import Path
from datetime import datetime
from hashlib import sha256
import json
import pytest
from tools import readiness64 as gates


def test_all_gates_and_missing_evidence_are_independent() -> None:
    tasks={k:dict(train=n,dev=20,test=20) for k,n in (("teaching",30000),("intent",10000),("review",10000))}
    facts=dict(tasks=tasks,tokenized=50000,permissions=True,pc=True,retrieval=True,recovery=True,scale=True,tiny=True,forward=True,
               adapter=True,transfer=True,bundle=True,linux=True,budget=True,accumulation=8)
    r=gates.decision(facts)
    assert r["flags"]["TECHNICALLY_READY"]=="PASS" and r["flags"]["MODEL_ACCEPTED"]=="NOT_RUN"
    assert r["flags"]["SPEND_AUTHORIZED"] is False and r["missing"]==0
    assert r["train_steps"]["teaching"]==3750
    for k in ("permissions","pc","recovery","scale","tiny","forward","adapter","transfer","bundle","linux","budget"):
        result=gates.decision(dict(facts,**{k:False}))
        assert result["flags"]["TECHNICALLY_READY"]=="BLOCKED"
        assert not result["flags"]["SPEND_AUTHORIZED"]
    assert gates.decision(dict(facts,tokenized=49999))["missing"]==50000
    failed=gates.decision(dict(facts,failed=["RETRIEVAL"]))
    assert failed["flags"]["RETRIEVAL"]=="FAIL" and failed["flags"]["TECHNICALLY_READY"]=="BLOCKED"
    tasks["teaching"]["test"]=0
    assert gates.decision(facts)["flags"]["DATA_50000_READY"]=="BLOCKED"
    assert gates.decision({})["missing"]==50000


def test_receipt_rejects_wrong_revision_modified_log_and_failed_exit(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gates,"RUNS",tmp_path)
    folder=tmp_path/(datetime.now().strftime("%Y%m%d-%H%M%S")+"-fixture-launcher64")
    folder.mkdir()
    meta=dict(version="6.4",label="launcher64",source_digest="fixture",platform="Windows-test",workers="1",
              seed="0",catalog="kb",retrieval="fts",controls="0",minilm_configured=False)
    (folder/"run.json").write_text(json.dumps(meta))
    log=folder/"probe.log"
    log.write_bytes(b"test only")
    step=dict(exit=0,step="probe",command=["python","-m","tools.launcher64"],log_sha256=sha256(log.read_bytes()).hexdigest())
    receipt=folder/"steps.jsonl"
    receipt.write_text(json.dumps(step)+"\n")
    def check(revision: str="fixture") -> Path:
        return gates.receipt("launcher64",["probe"],revision,"kb")
    assert check()==folder
    with pytest.raises(ValueError):
        check("stale")
    log.write_bytes(b"changed")
    with pytest.raises(ValueError):
        check()
    log.write_bytes(b"test only")
    receipt.write_text(json.dumps(dict(step,exit=1))+"\n")
    with pytest.raises(ValueError):
        check()

def test_failed_retrieval_preserves_selected_model(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    Path(".git").mkdir()
    gates.RUNS.mkdir(parents=True)
    monkeypatch.setattr(gates,"source_digest",lambda _: "isolated")
    monkeypatch.setattr(gates,"metadata",lambda _: {})
    monkeypatch.setattr(gates,"verified",lambda *a,**kw: None)
    def failed(*args: object) -> None:
        raise gates.FailedRun("audit-held")
    monkeypatch.setattr(gates,"receipt",failed)
    result=gates.collect("8b","3090")
    assert result["base"]=="8b" and result["flags"]["RETRIEVAL"]=="FAIL"
    assert result["flags"]["SPEND_AUTHORIZED"] is False
