from datetime import datetime,timedelta
from hashlib import sha256
from pathlib import Path
import json
import pytest
from tools.readiness70 import receipt,threshold


@pytest.mark.parametrize("bad",["missing","stale","revision","model","catalog","suite","count","tamper","digest","command","none"])
def test_reject_inconsistent_receipt(tmp_path:Path,bad:str)->None:
    now=datetime.now()-timedelta(days=31 if bad=="stale" else 0)
    path=tmp_path/(now.strftime("%Y%m%d-%H%M%S")+"-abc123-full70")
    path.mkdir()
    expected=dict(revision="a",source_digest="b",catalog="c",configured_model="d")
    meta=dict(**expected,label="full70",groups="catalog,python",version="7.0",seed="0",workers="1",
              platform="Windows-11",controls="0",retrieval="fts",minilm_configured=False)
    (path/"head.txt").write_text("a")
    if bad in ("revision","catalog","model","digest"):
        meta[{"model":"configured_model","digest":"source_digest"}.get(bad,bad)]="x"
    (path/"run.json").write_text(json.dumps(meta))
    rows=[]
    for step in ["buildKB","pytest"]:
        log=b"3060 passed" if step=="pytest" else b"catalog"
        if bad!="missing":
            (path/(step+".log")).write_bytes(log if bad!="tamper" else b"edited")
        row=dict(step=step,exit=0,log_sha256=sha256(log).hexdigest(),command=["python","-m","tools.coach_kb","build"])
        if step=="pytest":
            row["command"]=["python","-m","pytest","-q","--tb=short"]+(["test.py"] if bad=="command" else [])
            row["counts"]=dict(passed=3060 if bad!="count" else 3061,failed=0,skipped=0,errors=0)
        rows.append(row)
    (path/"steps.jsonl").write_text("".join(json.dumps(r)+"\n" for r in (rows[:1] if bad=="suite" else rows)))
    if bad=="none":
        receipt(path,"full70",expected)
    else:
        with pytest.raises((ValueError,OSError)):
            receipt(path,"full70",expected)


def test_successful_report_is_not_a_pass()->None:
    assert not threshold(150,130,139,.89999)
    assert not threshold(150,126,150,.95)
    assert not threshold(150,130,137,.96)
    assert threshold(150,128,138,.90)
