"""Private ledger adjacent to the library, excluded from learner backups."""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Iterator, Literal
from uuid import uuid4
import re

from pydantic import BaseModel, ConfigDict, Field

MODEL = "gemini-helium"
# Integer nano-USD. Standard text rate, no implicit-cache discount.
INPUT, OUTPUT = 1500, 7500
NANO = 10**9
MAX_OUTPUT = 1280
MAX_INPUT = 14000
HOLD = MAX_INPUT * INPUT + MAX_OUTPUT * OUTPUT


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    provider: Literal["offline", "ollama", "gemini"] = "offline"
    limit: float = Field(default=5, ge=0, le=100, allow_inf_nan=False)
    consent: bool = False


def period() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m")


class Budget:
    def __init__(self, library: Path):
        self.file = library.with_name(library.name + ".coach11.sqlite3")

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        self.file.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(self.file, timeout=3)
        try:
            with db:
                names={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if "calls" in names and "resolutions" not in names:
                    # Old ledgers are kept intact. Never back up the learner library here.
                    backup=self.file.with_suffix(".pre12.sqlite3")
                    if not backup.exists():
                        temp=backup.with_name(backup.name+uuid4().hex+".sqlite3")
                        copy=sqlite3.connect(temp)
                        try:
                            db.backup(copy)
                        finally:
                            copy.close()
                        temp.replace(backup)
                db.execute("BEGIN IMMEDIATE")
                db.execute("CREATE TABLE IF NOT EXISTS config (id INTEGER PRIMARY KEY, provider TEXT, cap INTEGER, epoch TEXT)")
                db.execute("INSERT OR IGNORE INTO config VALUES (1,'offline',?, '')", (5*NANO,))
                db.execute("""CREATE TABLE IF NOT EXISTS calls (
                    id TEXT PRIMARY KEY, month TEXT, cost INTEGER, state TEXT, auto INTEGER,
                    inputs INTEGER, outputs INTEGER, thoughts INTEGER)""")
                db.execute("""CREATE TABLE IF NOT EXISTS resolutions (
                    id TEXT PRIMARY KEY, state TEXT, proof TEXT UNIQUE, at TEXT DEFAULT CURRENT_TIMESTAMP)""")
                db.execute("""CREATE TABLE IF NOT EXISTS trials (
                    name TEXT PRIMARY KEY, id TEXT UNIQUE, at TEXT DEFAULT CURRENT_TIMESTAMP)""")
                yield db
        finally:
            db.close()

    def status(self, settings: Settings | None = None) -> dict:
        with self.transaction() as db:
            if settings:
                if settings.provider == "gemini" and not settings.consent:
                    raise ValueError("consent")
                db.execute("UPDATE config SET provider=?,cap=?,epoch=?",
                           (settings.provider, round(settings.limit*NANO), uuid4().hex))
            provider, cap, epoch = db.execute("SELECT provider,cap,epoch FROM config").fetchone()
            cost, pending = db.execute("""SELECT COALESCE(SUM(cost),0),COUNT(*) FILTER (WHERE state='held')
                FROM calls WHERE month=?""", (period(),)).fetchone()
            held = db.execute("SELECT COALESCE(SUM(cost),0) FROM calls WHERE month=? AND state='held'",(period(),)).fetchone()[0]
            return dict(provider=provider, limit=cap/NANO, spent=cost/NANO, pending=pending,
                        measured=(cost-held)/NANO, held=held/NANO, available=max(0,cap-cost)/NANO,
                        warning=cost*5 >= cap*4, estimate=HOLD/NANO, model=MODEL, epoch=epoch)

    def reserve(self, uid: str, epoch: str, auto: bool = False, case: str = "") -> str:
        with self.transaction() as db:
            provider, cap, current = db.execute("SELECT provider,cap,epoch FROM config").fetchone()
            if provider != "gemini" or not epoch or current != epoch:
                return "consent"
            if db.execute("SELECT 1 FROM calls WHERE id=?", (uid,)).fetchone():
                return "duplicate"
            month = period()
            cost = db.execute("SELECT COALESCE(SUM(cost),0) FROM calls WHERE month=?", (month,)).fetchone()[0]
            from .trials14 import ORDER, HOLD as HOLD14
            pc14=bool(auto and case in ORDER)
            hold=HOLD14 if pc14 else HOLD
            if cost + hold > cap:
                return "budget"
            campaign=auto and case in ("G1","G2","G3")
            if pc14:
                from .trials14 import reserve
                if reason:=reserve(db,uid,epoch,case):
                    return reason
            elif campaign:
                from .trials13 import reserve
                if reason:=reserve(db,uid,epoch,case):
                    return reason
            elif auto:
                n, total = db.execute("SELECT COUNT(*),COALESCE(SUM(cost),0) FROM calls WHERE auto=1").fetchone()
                if n >= 3 or max(n*HOLD,total) + HOLD > NANO//10:
                    return "test_limit"
                if case:
                    if case not in {"L1","L2","L3"} or db.execute("SELECT 1 FROM trials WHERE name=?",(case,)).fetchone():
                        return "duplicate"
                    db.execute("INSERT INTO trials(name,id) VALUES (?,?)",(case,uid))
            db.execute("INSERT INTO calls VALUES (?,?,?,'held',?,0,0,0)", (uid, month, hold, 14 if pc14 else 13 if campaign else int(auto)))
        return ""

    def settle(self, uid: str, inputs: int, outputs: int, thoughts: int) -> float:
        cost = inputs*INPUT + (outputs+thoughts)*OUTPUT
        with self.transaction() as db:
            db.execute("""UPDATE calls SET cost=?, state='measured', inputs=?,outputs=?,thoughts=?
                         WHERE id=? AND state='held'""", (cost, inputs, outputs, thoughts, uid))
        return cost/NANO


    def clear(self, uid: str, state: Literal["unsent","no_charge"], proof: str) -> bool:
        """Backend-only. HTTP codes and elapsed time are never proof."""
        if state not in {"no_charge","unsent"} or not re.fullmatch(r"[0-9a-f]{64}",proof):
            raise ValueError("proof")
        with self.transaction() as db:
            if db.execute("SELECT 1 FROM resolutions WHERE proof=?",(proof,)).fetchone():
                return False
            row=db.execute("UPDATE calls SET cost=0,state=? WHERE id=? AND state='held'",(state,uid))
            if row.rowcount!=1:
                return False
            db.execute("INSERT INTO resolutions(id,state,proof) VALUES(?,?,?)",(uid,state,proof))
            if state=="unsent":
                db.execute("UPDATE calls SET auto=0 WHERE id=?",(uid,))
                db.execute("DELETE FROM trials WHERE id=?",(uid,))
            return True

    def trials(self) -> dict:
        with self.transaction() as db:
            count,spent,held=db.execute("""SELECT COUNT(*),COALESCE(SUM(cost),0),
                COALESCE(SUM(CASE WHEN state='held' THEN cost ELSE 0 END),0) FROM calls WHERE auto=1""").fetchone()
            return dict(count=count, committed=spent/NANO, held=held/NANO,
                        remaining=max(0,min(3-count,(NANO//10-max(spent,count*HOLD))//HOLD)),
                        cases=dict(db.execute("SELECT name,id FROM trials WHERE name IN ('L1','L2','L3')")))
