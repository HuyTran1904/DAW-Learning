"""Backend-only campaign. A live process flag cannot create authority."""
from dataclasses import dataclass
from hashlib import sha256
import os
import sqlite3
from pathlib import Path

from .budget11 import Budget, NANO, MODEL, INPUT, OUTPUT
from .trials12 import LIBRARY, Trial
from .gemini11 import Context
from .teaching14 import VERSION

MAX_INPUT=6800
MAX_OUTPUT=832
HOLD=MAX_INPUT*INPUT+MAX_OUTPUT*OUTPUT
ORDER=tuple(f"H{i}" for i in range(1,7))
SCOPE="pc-14/H1-H6/"+MODEL+"/"+VERSION


def report(library: Path=LIBRARY) -> dict:
    result=dict(campaign=SCOPE,authorized=0,remaining=0,held=0.,cost=0.,cases=[],count=0)
    path=Budget(library).file
    if not path.exists():
        return result
    from contextlib import closing
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"calls","config","trials"}<=tables:
            return result
        count,cost,held=db.execute("""SELECT COUNT(*),COALESCE(SUM(cost),0),
            COALESCE(SUM(CASE WHEN state='held' THEN cost ELSE 0 END),0) FROM calls WHERE auto=14""").fetchone()
        cases=[r[0] for r in db.execute("SELECT name FROM trials WHERE name IN ('H1','H2','H3','H4','H5','H6') ORDER BY name")]
        result.update(count=count,cost=cost/NANO,held=held/NANO,cases=cases)
        if "consent14" in tables:
            grant=db.execute("""SELECT quota,ceiling FROM consent14 JOIN config USING(epoch)
                WHERE scope=? AND provider='gemini' AND quota BETWEEN 1 AND 6
                AND ceiling BETWEEN 1 AND ?""",(SCOPE,NANO//10)).fetchone()
            if grant and len(cases)==count:
                result.update(authorized=grant[0],remaining=max(0,min(grant[0]-count,
                    (grant[1]-max(count*HOLD,cost))//HOLD)))
    return result


def authorize(library: Path, quota: int, ceiling: int) -> None:
    if not (1<=quota<=6 and 0<ceiling<=NANO//10):
        raise ValueError("campaign limits")
    with Budget(library).transaction() as db:
        provider,epoch=db.execute("SELECT provider,epoch FROM config WHERE id=1").fetchone()
        if provider!="gemini" or not epoch:
            raise ValueError("consent")
        db.execute("""CREATE TABLE IF NOT EXISTS consent14
            (scope TEXT PRIMARY KEY,epoch TEXT,quota INTEGER,ceiling INTEGER)""")
        db.execute("INSERT OR REPLACE INTO consent14 VALUES (?,?,?,?)",(SCOPE,epoch,quota,ceiling))


def reserve(db: sqlite3.Connection, uid: str, epoch: str, case: str) -> str:
    if case not in ORDER or not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='consent14'").fetchone():
        return "consent"
    grant=db.execute("SELECT quota,ceiling FROM consent14 WHERE scope=? AND epoch=?",(SCOPE,epoch)).fetchone()
    if not grant:
        return "consent"
    if db.execute("SELECT 1 FROM trials WHERE name=?",(case,)).fetchone():
        return "duplicate"
    count,total=db.execute("SELECT COUNT(*),COALESCE(SUM(cost),0) FROM calls WHERE auto=14").fetchone()
    if count>=min(6,grant[0]) or max(count*HOLD,total)+HOLD>min(grant[1],NANO//10):
        return "test_limit"
    db.execute("INSERT INTO trials(name,id) VALUES (?,?)",(case,uid))
    return ""


def permission() -> str:
    if os.getenv("CI") or os.getenv("PYTEST_CURRENT_TEST") or os.getenv("DAW_RUN"):
        return "disabled"
    if os.getenv("DAW_LIBRARY") and Path(os.environ["DAW_LIBRARY"]).resolve()!=LIBRARY.resolve():
        return "library"
    if os.getenv("DAW_LESSON13")=="1" or os.getenv("DAW_LIVE14")!=SCOPE or os.getenv("DAW_LESSON14")!="1":
        return "flag"
    if not os.getenv("GEMINI_API_KEY","").strip():
        return "missing_key"
    if not report()["remaining"]:
        return "consent"
    if Budget(LIBRARY).status()["available"]<HOLD/NANO:
        return "budget"
    return ""


@dataclass
class Trial14(Trial):
    def options(self, context: Context, epoch: str) -> dict:
        if self.digest or epoch!=self.epoch or self.case not in ORDER:
            raise ValueError("stale")
        self.digest=sha256((VERSION+context.model_dump_json()).encode()).hexdigest()
        if self.transport is None and (self.expected!=self.digest or permission()):
            raise ValueError("preflight")
        return dict(case=self.case,auto=True,transport=self.transport)
