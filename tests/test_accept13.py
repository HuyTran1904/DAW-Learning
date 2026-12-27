"""Offline negative controls for the receipt verifier. Never open a learner database."""
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from contextlib import closing

import pytest

from tools.accept13 import reconcile


@pytest.fixture
def evidence(tmp_path: Path) -> tuple[Path, Path, Path]:
    root = tmp_path/"receipts"
    folder = root/"test"
    folder.mkdir(parents=True)
    index = tmp_path/"index.html"
    index.write_bytes(b"offline test only")
    ledger = tmp_path/"controls.db"
    historical = json.loads((Path(__file__).parents[1]/"docs/v13/live-results.json").read_bytes())
    with closing(sqlite3.connect(ledger)) as db, db:
        db.execute("CREATE TABLE trials(name,at,id)")
        db.execute("CREATE TABLE calls(id,auto,state,inputs,outputs,thoughts,cost)")
        for item in historical["cases"]:
            uid = item["request_id"]
            case = item["case"]
            db.execute("INSERT INTO trials VALUES(?,?,?)", (case, item["time"], uid))
            db.execute("INSERT INTO calls VALUES(?,13,'measured',?,?,?,?)",
                       (uid, *item["tokens"], item["nano_usd"]))
            i, o, t = item["tokens"]
            audit = dict(item, requested=item["model"], received=item["model"], applied=item["fields"],
                         reason="", input_tokens=i, output_tokens=o, thoughts=t, usd=item["nano_usd"]/10**9)
            row = dict(item, id=uid, audit=audit, status="PASS", campaign="pc13", mode="live",
                       check=item.get("check_digest"), build=sha256(index.read_bytes()).hexdigest())
            if case == "G3":
                for j, step in enumerate(row["trace"]):
                    step.update(tasks=["force","eq"], ids=item["source_ids"] if j else [],
                                skipped=[] if j else item["skipped"],
                                reason=["task_mismatch", "", "covered"][j])
            dry = dict(row, mode="mock", id="offline",
                       audit=dict(audit, request_id="offline", status="simulated", provider="mock"))
            for suffix, data in (("mock", dry), ("live", row)):
                (folder/f"{case}-{suffix}.json").write_text(json.dumps(data), encoding="utf8")
    return root, ledger, index


@pytest.mark.parametrize("error", [
    "mock", "fields", "revision", "dom", "source", "trace", "cost", "usage", "stale",
    "held", "duplicate", "missing", "build", "preflight", "wrong_model", "extra_call",
])
def test_reject_invalid_receipts(evidence: tuple[Path, Path, Path], error: str) -> None:
    root, db, index = evidence
    original = db.read_bytes()
    assert reconcile(*evidence)["status"] == "PASS"
    assert db.read_bytes() == original
    path = root/"test"/("G2-live.json" if error=="revision" else "G3-live.json")
    item = json.loads(path.read_bytes())
    if error=="mock":
        item["mode"]="mock"
    elif error=="fields":
        item["audit"]["applied"].remove("check")
    elif error=="revision":
        item["revision"]="0"*20
    elif error=="dom":
        item["dom"]=False
    elif error=="source":
        item["source_ids"][0]="fl-fpc"
    elif error=="trace":
        item["trace"][1]["covered"]=1
    elif error=="cost":
        item["audit"]["usd"]=0
    elif error=="usage":
        item["audit"]["thoughts"]+=1
    elif error=="stale":
        item["digest"]="0"*64
    elif error=="build":
        index.write_bytes(b"different")
    elif error=="preflight":
        path.with_name("G3-mock.json").write_bytes(path.read_bytes())
    elif error=="wrong_model":
        item["audit"]["received"]="another"
    elif error=="duplicate":
        (root/"copy").mkdir()
        (root/"copy"/path.name).write_bytes(path.read_bytes())
    else:
        with closing(sqlite3.connect(db)) as con, con:
            con.execute({"held":"UPDATE calls SET state='held'",
                         "missing":"DELETE FROM calls",
                         "extra_call":"INSERT INTO calls SELECT * FROM calls LIMIT 1"}[error])
    path.write_text(json.dumps(item), encoding="utf8")
    with pytest.raises(ValueError):
        reconcile(*evidence)
