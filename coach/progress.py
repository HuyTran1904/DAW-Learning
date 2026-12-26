"""Local learner-owned checklist and course notes, keyed by stable skill ID."""
from contextlib import closing
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from .curriculum import BY_ID


@dataclass(frozen=True)
class LessonProgress:
    studied: bool = False
    practiced: bool = False
    reviewed: bool = False
    resources: str = ""
    evidence: str = ""
    updated: str = field(default="", compare=False)

    @property
    def steps(self) -> int:
        return sum((self.studied, self.practiced, self.reviewed))


SCHEMA = """CREATE TABLE IF NOT EXISTS lesson_progress (
    skill TEXT PRIMARY KEY, studied INTEGER NOT NULL, practiced INTEGER NOT NULL,
    reviewed INTEGER NOT NULL, resources TEXT NOT NULL, evidence TEXT NOT NULL
)"""


def _has_timestamp(conn: sqlite3.Connection) -> bool:
    return any(col[1] == "updated" for col in conn.execute("PRAGMA table_info(lesson_progress)"))


def load_progress(path: Path) -> dict[str, LessonProgress]:
    with closing(sqlite3.connect(path)) as conn:
        conn.execute(SCHEMA)
        updated = "updated" if _has_timestamp(conn) else "''"
        rows = conn.execute(f"SELECT skill, studied, practiced, reviewed, resources, evidence, {updated} "
                            f"FROM lesson_progress ORDER BY {updated} DESC, rowid DESC")
        return {key: LessonProgress(bool(a), bool(b), bool(c), resources, evidence, stamp)
                for key, a, b, c, resources, evidence, stamp in rows if key in BY_ID}


class ProgressConflict(ValueError):
    """Another editor saved a new revision before this write."""


def save_progress(path: Path, skill: str, entry: LessonProgress, *, expected: str | None = None) -> None:
    if skill not in BY_ID:
        raise ValueError("Kỹ năng không tồn tại.")
    if max(len(entry.resources), len(entry.evidence)) > 4000:
        raise ValueError("Mỗi phần ghi chú có thể chứa tối đa 4.000 ký tự.")
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute(SCHEMA)
        if expected is not None:
            conn.execute("BEGIN IMMEDIATE")
            stamp = "updated" if _has_timestamp(conn) else "''"
            row = conn.execute(f"SELECT {stamp} FROM lesson_progress WHERE skill=?", (skill,)).fetchone()
            if (row[0] if row else "") != expected:
                raise ProgressConflict
        if entry.steps == 0 and not (entry.resources.strip() or entry.evidence.strip()):
            conn.execute("DELETE FROM lesson_progress WHERE skill=?", (skill,))
        else:
            if not _has_timestamp(conn):
                conn.execute("ALTER TABLE lesson_progress ADD COLUMN updated TEXT NOT NULL DEFAULT ''")
            conn.execute("""INSERT INTO lesson_progress(skill,studied,practiced,reviewed,resources,evidence,updated)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(skill) DO UPDATE SET studied=excluded.studied, practiced=excluded.practiced,
                reviewed=excluded.reviewed, resources=excluded.resources, evidence=excluded.evidence, updated=excluded.updated""",
                         (skill, entry.studied, entry.practiced, entry.reviewed,
                          entry.resources.strip(), entry.evidence.strip(), datetime.now(timezone.utc).isoformat()))
