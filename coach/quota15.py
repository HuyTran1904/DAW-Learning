"""PC15 grants never borrow a previous campaign's permission. Amounts in nano-USD."""
from __future__ import annotations

from contextlib import closing
from hashlib import sha256
from pathlib import Path
import os
import sqlite3
import time
from typing import Literal
from uuid import uuid4

from .budget11 import Budget, NANO, period

MODEL="gemini-3.1-flash-lite"
VERSION="15.0.1-text-13"
INPUT,OUTPUT=250,1500
IN_MAX,OUT_MAX=16000,2048
HOLD=INPUT*IN_MAX+OUTPUT*OUT_MAX
CAP=NANO//10
CASES=tuple("G"+str(i) for i in range(1,7))
Scope=Literal["daily","matrix"]


def build() -> str:
    root=Path(__file__).resolve().parents[1]
    digest=sha256()
    for path in [root/"frontend/dist/index.html",*sorted((root/"api").glob("*.py")),*sorted((root/"coach").glob("*.py"))]:
        if path.is_file():
            digest.update(path.name.encode())
            digest.update(path.read_bytes().replace(b"\r\n",b"\n"))
    return digest.hexdigest()


def slot(case:str) -> str:
    """Distinct contracts require new consent. Old rows stay charged to the cap."""
    return VERSION+":"+case


def init(db:sqlite3.Connection) -> None:
    db.execute("""CREATE TABLE IF NOT EXISTS grant15(
      scope TEXT PRIMARY KEY,epoch TEXT,expires INTEGER,build TEXT,contract TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS requests15(
      id TEXT PRIMARY KEY,scope TEXT,epoch TEXT,slot TEXT,created INTEGER,build TEXT,receipt TEXT,
      UNIQUE(scope,slot))""")


def approve(b:Budget,scope:Scope) -> str:
    if scope not in ("daily","matrix"):
        raise ValueError("scope")
    now=int(time.time())
    expires=now+86400
    if scope=="matrix" and "DAW_MATRIX15_UNTIL" in os.environ:
        # A sequence of independently approved fixes can share a shorter window.
        expires=min(expires,int(os.environ["DAW_MATRIX15_UNTIL"]))
        if expires<=now:
            raise ValueError("expired matrix window")
    signature=build()
    with b.transaction() as db:
        init(db)
        previous=db.execute("SELECT epoch,expires,build,contract FROM grant15 WHERE scope=?",(scope,)).fetchone()
        if previous and previous[1]>now and previous[2]==signature and previous[3]==VERSION:
            if expires<previous[1]:
                db.execute("UPDATE grant15 SET expires=? WHERE scope=?",(expires,scope))
            return previous[0]
        epoch=uuid4().hex
        db.execute("INSERT OR REPLACE INTO grant15 VALUES(?,?,?,?,?)",
                   (scope,epoch,expires,signature,VERSION))
    return epoch


def revoke(b:Budget,scope:Scope) -> None:
    with b.transaction() as db:
        init(db)
        db.execute("DELETE FROM grant15 WHERE scope=?",(scope,))


def report(b:Budget,scope:Scope) -> dict:
    out=dict(scope=scope,model=MODEL,active=False,epoch="",expires=0,estimate=HOLD/NANO,
             count=0,spent=0.,held=0.,remaining=0,cases=[],cap=CAP/NANO)
    if not b.file.exists():
        return out
    with closing(sqlite3.connect(b.file.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='grant15'").fetchone():
            return out
        grant=db.execute("SELECT epoch,expires,build,contract FROM grant15 WHERE scope=?",(scope,)).fetchone()
        if grant:
            out.update(epoch=grant[0],expires=grant[1],active=grant[1]>time.time() and grant[2]==build() and grant[3]==VERSION)
        rows=db.execute("""SELECT slot,cost,state FROM requests15 JOIN calls USING(id)
            WHERE scope=? AND (?='matrix' OR epoch=?)""",(scope,scope,out["epoch"])).fetchall()
        cap=db.execute("SELECT cap FROM config WHERE id=1").fetchone()[0]
        monthly=db.execute("SELECT COALESCE(SUM(cost),0) FROM calls WHERE month=?",(period(),)).fetchone()[0]
    cost=sum(r[1] for r in rows)
    held=sum(r[1] for r in rows if r[2]=="held")
    current={slot(case):case for case in CASES}
    cases=[current[r[0]] for r in rows if r[0] in current]
    count=len(cases) if scope=="matrix" else len(rows)
    remaining=max(0,min(6-count,(CAP-cost)//HOLD,(cap-monthly)//HOLD))
    out.update(count=count,spent=(cost-held)/NANO,held=held/NANO,
               remaining=remaining if out["active"] else 0,cases=cases)
    return out


def reserve(b:Budget,scope:Scope,epoch:str,uid:str,case:str) -> str:
    if (scope=="matrix" and case not in CASES) or (scope=="daily" and case):
        return "consent"
    signature=build()
    with b.transaction() as db:
        init(db)
        if not epoch or not db.execute("SELECT 1 FROM grant15 WHERE scope=? AND epoch=? AND expires>? AND build=? AND contract=?",
                 (scope,epoch,time.time(),signature,VERSION)).fetchone():
            return "consent"
        name=slot(case) if case else uid
        if db.execute("SELECT 1 FROM calls WHERE id=?",(uid,)).fetchone() or db.execute(
                "SELECT 1 FROM requests15 WHERE scope=? AND slot=?",(scope,name)).fetchone():
            return "duplicate"
        count,cost=db.execute("""SELECT COUNT(CASE WHEN scope='daily' OR substr(slot,1,?)=? THEN 1 END),
            COALESCE(SUM(cost),0) FROM requests15 JOIN calls USING(id)
            WHERE scope=? AND (?='matrix' OR epoch=?)""",(len(VERSION)+1,VERSION+":",scope,scope,epoch)).fetchone()
        cap=db.execute("SELECT cap FROM config WHERE id=1").fetchone()[0]
        month=period()
        total=db.execute("SELECT COALESCE(SUM(cost),0) FROM calls WHERE month=?",(month,)).fetchone()[0]
        if count>=6 or cost+HOLD>CAP or total+HOLD>cap:
            return "budget"
        db.execute("INSERT INTO calls VALUES (?,?,?,'held',?,0,0,0)",(uid,month,HOLD,15 if case else 0))
        db.execute("INSERT INTO requests15 VALUES (?,?,?,?,?,?,NULL)",(uid,scope,epoch,name,int(time.time()),signature))
    return ""


def settle(b:Budget,uid:str,usage:dict) -> float | None:
    counts=[usage.get(k,0) for k in ("promptTokenCount","candidatesTokenCount","thoughtsTokenCount")]
    if not all(type(n) is int and n>=0 for n in counts) or not counts[0] or not counts[1]:
        return None
    if usage.get("totalTokenCount")!=sum(counts) or counts[0]>IN_MAX or sum(counts[1:])>OUT_MAX:
        return None
    cost=INPUT*counts[0]+OUTPUT*sum(counts[1:])
    with b.transaction() as db:
        if db.execute("""UPDATE calls SET cost=?,state='measured',inputs=?,outputs=?,thoughts=?
            WHERE id=? AND state='held' AND EXISTS (SELECT 1 FROM requests15 WHERE id=?)""",
                (cost,*counts,uid,uid)).rowcount!=1:
            return None
    return cost/NANO
