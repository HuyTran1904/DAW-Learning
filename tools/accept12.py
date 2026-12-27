"""Reconcile existing 12.0 receipts without submitting requests or opening a writable ledger."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
from contextlib import closing
from decimal import Decimal
from typing import Any

from coach.budget11 import Budget, INPUT, MODEL, NANO, OUTPUT
from coach.trials12 import LIBRARY, ORDER, ROOT


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def validate(case: str, receipt: dict, preflight: dict, ledger: sqlite3.Row, build: str) -> dict:
    audit=receipt["audit"]
    request_id=ledger["id"]
    require(receipt["case"]==case==ledger["name"] and receipt["mode"]=="live"
            and receipt["status"]=="PASS" and receipt["dom"] is True,"not a live DOM pass")
    require(bool(re.fullmatch("[a-f0-9]{40}",receipt["sha"])) and receipt["build"]==build,"build")
    require(audit["provider"]=="gemini" and audit["status"]=="applied" and audit["calls"]==1
            and audit["http_status"]==200 and audit["requested"]==MODEL==audit["received"]
            and not audit["held"] and not audit["reason"] and audit["elapsed_ms"]>0
            and set(audit["applied"])=={"method","check","evidence_ids"},"provider")
    require(audit["request_id"]==receipt["id"]==request_id and ledger["auto"]==1
            and ledger["state"]=="measured" and bool(re.fullmatch("[a-f0-9]{20}",audit["revision"])),"ledger")
    require(preflight["mode"]=="mock" and preflight["audit"]["provider"]=="mock"
            and preflight["status"]=="PASS" and preflight["dom"] is True
            and preflight["audit"]["request_id"]!=request_id
            and preflight["audit"]["revision"]==audit["revision"]
            and all(preflight[key]==receipt[key] for key in ("case","build","sha","digest"))
            and bool(re.fullmatch("[a-f0-9]{64}",receipt["digest"])),"preflight")
    time=datetime.fromisoformat(receipt["time"])
    reserved=datetime.fromisoformat(ledger["at"]).replace(tzinfo=timezone.utc)
    require(datetime.fromisoformat(preflight["time"])<=time
            and -1<=(reserved-time).total_seconds()<=100,"ledger time")
    tokens=[audit[k] for k in ("input_tokens","output_tokens","thoughts")]
    require(all(type(t) is int and t>=0 for t in tokens) and min(tokens[:2])>0
            and tokens==[ledger[k] for k in ("inputs","outputs","thoughts")],"usage")
    cost=tokens[0]*INPUT+sum(tokens[1:])*OUTPUT
    require(cost==ledger["cost"]==Decimal(str(audit["usd"]))*NANO,"cost")
    result=dict(case=case,sha=receipt["sha"],build=build,time=receipt["time"],
                digest=receipt["digest"],request_id=request_id,revision=audit["revision"],
                model=MODEL,tokens=tokens,nano_usd=cost,elapsed_ms=audit["elapsed_ms"],
                http_status=200,calls=1,fields=sorted(audit["applied"]),provider="gemini",
                status="applied",dom=True,held=False)
    if case=="L2":
        require(receipt["revision"]==audit["revision"] and receipt["finding"]=="b2-grid"
                and bool(re.fullmatch("[a-f0-9]{64}",receipt["check"])),"paired revision")
        result.update(finding=receipt["finding"],check_digest=receipt["check"])
    else:
        sources=["trap-potila","fl-mixer"] if case=="L1" else ["fl-swing-mix","trap-potila"]
        require(receipt["source_ids"]==sources and sorted(receipt["used"])==["S0","S1"],"sources")
        result.update(source_ids=sources,used=receipt["used"])
        if case=="L3":
            trace=receipt["trace"]
            require(len(trace)==3 and [s["tool"] for s in trace]==["chapter","graph","verify"]
                    and [s["next"] for s in trace]==["expand","verify","finish"]
                    and all(s["total"]==2 for s in trace)
                    and trace[0]["covered"]<2 and trace[-1]["reason"]=="covered"
                    and trace[1]["ids"] and set(trace[1]["ids"])<=set(sources)
                    and trace[1]["covered"]==trace[2]["covered"]==2 and trace[2]["ids"]==sources,
                    "agent coverage")
            result["trace"]=[{k:s[k] for k in ("tool","ids","result","covered","total","ms","next","reason")}
                             for s in trace]
    return result


def reconcile(folder: Path, file: Path, index: Path) -> dict[str,Any]:
    with closing(sqlite3.connect(file.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute("BEGIN")
        rows=db.execute("SELECT t.name,t.at,c.* FROM trials t JOIN calls c USING(id)").fetchall()
        count=db.execute("SELECT COUNT(*) FROM calls WHERE auto=1").fetchone()[0]
    require(count==len(rows)==3 and {r["name"] for r in rows}==set(ORDER),"incomplete ledger")
    build=sha256(index.read_bytes()).hexdigest()
    cases=[]
    for row in sorted(rows,key=lambda r:r["name"]):
        case=row["name"]
        live=[item for path in folder.glob(f"{case}-live-*.json")
              if (item:=json.loads(path.read_bytes())).get("id")==row["id"]]
        require(len(live)==1,"missing or duplicate receipt")
        receipt=live[0]
        before=[m for path in folder.glob(f"{case}-mock-*.json")
                if (m:=json.loads(path.read_bytes())).get("digest")==receipt["digest"]
                and m.get("sha")==receipt["sha"] and m["time"]<=receipt["time"]]
        require(bool(before),"missing preflight")
        cases.append(validate(case,receipt,max(before,key=lambda m:m["time"]),row,build))
    cost=sum(c["nano_usd"] for c in cases)
    require(cost<=NANO//10 and len({r["request_id"] for r in cases})==3,"cap")
    return dict(status="PASS",cases=cases,calls=count,held=0,estimated_usd=cost/NANO,
                remaining_calls=0,invoice=None)


if __name__=="__main__":
    try:
        report=reconcile(ROOT/".local-grading/v12/receipts",Budget(LIBRARY).file,
                         ROOT/"frontend/dist/index.html")
    except (OSError,sqlite3.Error,ValueError,TypeError,KeyError,ArithmeticError):
        raise SystemExit("BLOCKED: missing or inconsistent live evidence")
    print(json.dumps(report,ensure_ascii=False,indent=2))
