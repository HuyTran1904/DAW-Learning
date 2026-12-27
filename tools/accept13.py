"""Verify the owner's existing PC13 trial receipts. No provider or writable DB."""
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
from uuid import UUID

from coach.budget11 import Budget, INPUT, MODEL, NANO, OUTPUT
from coach.trials12 import ROOT
from coach.trials13 import LIBRARY, ORDER, SCOPE, VERSION
from tools.accept12 import require

FIELDS = {"intent", "evidence_ids", "hypothesis", "exercise", "check"}
EXPECTED = {
    "G1": (["fl-edit"], ["S0"]),
    "G2": ([], ["M0", "M1"]),
    "G3": (["fl-velocity", "fl-peq2"], ["S0", "S1"]),
}


def validate(row: sqlite3.Row, live: dict, dry: dict, build: str) -> dict:
    """Return only checked fields. Never copy arbitrary provider or prompt content."""
    case, audit = row["name"], live["audit"]
    uid = str(UUID(row["id"]))
    require(live["mode"] == "live" and live["case"] == case and live["campaign"] == "pc13"
            and live["prompt_version"] == VERSION and live["build"] == build
            and live["status"] == "PASS" and live["dom"] is True, "live UI")
    require(live["id"] == uid == audit["request_id"] and row["auto"] == 13
            and row["state"] == "measured", "ledger")
    for field, size in ((live["sha"], 40), (live["digest"], 64), (audit["revision"], 20)):
        require(len(field) == size and bool(re.fullmatch("[0-9a-f]+", field)), "fingerprint")
    require(audit["provider"] == "gemini" and audit["requested"] == MODEL == audit["received"]
            and audit["calls"] == 1 and audit["http_status"] == 200 and audit["status"] == "applied"
            and not audit["reason"] and audit["held"] is False and audit["elapsed_ms"] > 0
            and sorted(audit["applied"]) == sorted(FIELDS), "provider")
    require(dry["mode"] == dry["audit"]["provider"] == "mock" and dry["audit"]["status"] == "simulated"
            and dry["id"] == dry["audit"]["request_id"] != uid
            and dry["audit"]["revision"] == audit["revision"] and dry["dom"] is True
            and all(live[k] == dry[k] for k in ("case", "campaign", "prompt_version", "build",
                                                "sha", "digest", "source_ids", "status")), "preflight")
    start = datetime.fromisoformat(live["time"])
    reserved = datetime.fromisoformat(row["at"]).replace(tzinfo=timezone.utc)
    require(datetime.fromisoformat(dry["time"]) <= start and -1 <= (reserved-start).total_seconds() <= 100,
            "reservation time")
    tokens = [audit[k] for k in ("input_tokens", "output_tokens", "thoughts")]
    require(all(type(v) is int and v >= 0 for v in tokens) and min(tokens[:2]) > 0
            and tokens == [row[k] for k in ("inputs", "outputs", "thoughts")], "usage")
    cost = tokens[0]*INPUT + sum(tokens[1:])*OUTPUT
    require(row["cost"] == cost == Decimal(str(audit["usd"]))*NANO, "cost")
    sources, evidence = EXPECTED[case]
    require(live["source_ids"] == sources and sorted(live["used"]) == evidence, "evidence")
    item = dict(case=case, sha=live["sha"], build=build, time=start.isoformat(), prompt_version=VERSION,
                digest=live["digest"], request_id=uid, revision=audit["revision"], model=MODEL,
                provider="gemini", calls=1, http_status=200, status="applied", dom=True, held=False,
                fields=sorted(FIELDS), elapsed_ms=audit["elapsed_ms"], tokens=tokens, nano_usd=cost,
                source_ids=sources, used=live["used"], fallback=None)
    if case == "G2":
        require(live["revision"] == audit["revision"] and live["finding"] == "b2-grid"
                and bool(re.fullmatch("[a-f0-9]{64}", live["check"])), "MIDI comparison")
        item.update(finding="b2-grid", check_digest=live["check"])
    if case == "G3":
        trace = live["trace"]
        require([s["tool"] for s in trace] == ["chapter", "graph", "verify"]
                and [s["next"] for s in trace] == ["expand", "verify", "finish"]
                and all(s["tasks"] == ["force", "eq"] and s["total"] == 2 for s in trace)
                and trace[0]["reason"] == "task_mismatch" and trace[0]["covered"] == 0
                and trace[0]["skipped"] == ["fl-fpc"] and trace[0]["result"] == "conflict"
                and all(s["ids"] == sources and s["covered"] == 2 and s["result"] == "matched"
                        for s in trace[1:]) and trace[-1]["reason"] == "covered"
                and all(type(s["ms"]) is int and s["ms"] >= 0 for s in trace)
                and sum(s["ms"] for s in trace) <= 4000, "agent coverage")
        item["trace"] = [{k: s[k] for k in ("tool", "result", "covered", "total", "next", "ms")} for s in trace]
        item["skipped"] = trace[0]["skipped"]
    return item


def reconcile(folder: Path, file: Path, index: Path) -> dict:
    with closing(sqlite3.connect(file.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        rows = db.execute("""SELECT t.name,t.at,c.* FROM calls c LEFT JOIN trials t USING(id)
                             WHERE c.auto=13 ORDER BY t.name""").fetchall()
    require(tuple(r["name"] for r in rows) == ORDER, "incomplete ledger")
    build = sha256(index.read_bytes()).hexdigest()
    cases = []
    for row in rows:
        case = row["name"]
        matches = [path for path in folder.glob(f"*/{case}-live.json")
                   if json.loads(path.read_bytes()).get("id") == row["id"]]
        require(len(matches) == 1, "missing or duplicate receipt")
        path = matches[0]
        cases.append(validate(row, json.loads(path.read_bytes()),
                              json.loads(path.with_name(case+"-mock.json").read_bytes()), build))
    total = sum(c["nano_usd"] for c in cases)
    require(len({c["sha"] for c in cases}) == 1 and len({c["request_id"] for c in cases}) == 3
            and total <= NANO//10, "build or cap")
    return dict(campaign=SCOPE, status="PASS", calls=3, remaining_calls=0, held=0,
                estimated_usd=total/NANO, invoice=None, cases=cases)


if __name__ == "__main__":
    try:
        result = reconcile(ROOT/".local-grading/v13/receipts", Budget(LIBRARY).file,
                           ROOT/"frontend/dist/index.html")
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError, ArithmeticError, AttributeError):
        raise SystemExit("BLOCKED: missing or inconsistent PC13 evidence")
    print(json.dumps(result, indent=2))
