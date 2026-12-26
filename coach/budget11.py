"""Private ledger adjacent to the library, excluded from learner backups."""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Iterator, Literal
from uuid import uuid4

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
                db.execute("BEGIN IMMEDIATE")
                db.execute("CREATE TABLE IF NOT EXISTS config (id INTEGER PRIMARY KEY, provider TEXT, cap INTEGER, epoch TEXT)")
                db.execute("INSERT OR IGNORE INTO config VALUES (1,'offline',?, '')", (5*NANO,))
                db.execute("""CREATE TABLE IF NOT EXISTS calls (
                    id TEXT PRIMARY KEY, month TEXT, cost INTEGER, state TEXT, auto INTEGER,
                    inputs INTEGER, outputs INTEGER, thoughts INTEGER)""")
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
            return dict(provider=provider, limit=cap/NANO, spent=cost/NANO, pending=pending,
                        warning=cost*5 >= cap*4, estimate=HOLD/NANO, model=MODEL, epoch=epoch)

    def reserve(self, uid: str, epoch: str, auto: bool = False) -> str:
        with self.transaction() as db:
            provider, cap, current = db.execute("SELECT provider,cap,epoch FROM config").fetchone()
            if not auto and (provider != "gemini" or not epoch or current != epoch):
                return "consent"
            if db.execute("SELECT 1 FROM calls WHERE id=?", (uid,)).fetchone():
                return "duplicate"
            month = period()
            cost = db.execute("SELECT COALESCE(SUM(cost),0) FROM calls WHERE month=?", (month,)).fetchone()[0]
            if cost + HOLD > cap:
                return "budget"
            if auto:
                n, total = db.execute("SELECT COUNT(*),COALESCE(SUM(cost),0) FROM calls WHERE auto=1").fetchone()
                if n >= 3 or total + HOLD > NANO//10:
                    return "test_limit"
            db.execute("INSERT INTO calls VALUES (?,?,?,'held',?,0,0,0)", (uid, month, HOLD, int(auto)))
        return ""

    def settle(self, uid: str, inputs: int, outputs: int, thoughts: int) -> float:
        cost = inputs*INPUT + (outputs+thoughts)*OUTPUT
        with self.transaction() as db:
            db.execute("""UPDATE calls SET cost=?, state='measured', inputs=?,outputs=?,thoughts=?
                         WHERE id=? AND state='held'""", (cost, inputs, outputs, thoughts, uid))
        return cost/NANO
