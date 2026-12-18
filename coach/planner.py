"""Daily time budgets and a local weekly learning objective."""
from contextlib import closing
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
import sqlite3

from .priorities import Task


@dataclass(frozen=True)
class Budget:
    total: int = 60
    it: int = 0
    piano: int = 15
    vocal: int = 0

    @property
    def production(self) -> int:
        return self.total - self.it - self.piano - self.vocal

    def validate(self) -> None:
        if any(type(v) is not int or not 0 <= v <= 1440 for v in (self.total, self.it, self.piano, self.vocal)):
            raise ValueError("Thời gian phải là số phút nguyên từ 0 đến 1440.")
        if self.production < 0:
            raise ValueError(f"Các phần đã đặt vượt quỹ ngày {-self.production} phút. Hãy giảm thời gian phân bổ.")


def practice_blocks(budget: Budget, tasks: list[Task]) -> list[tuple[Task, int]]:
    budget.validate()
    remaining = budget.production
    if not remaining or not tasks:
        return []
    # Reserve up to ten minutes per task. A nearly finished lesson can release
    # enough time for the next task even in a short session.
    selected: list[Task] = []
    caps: list[int] = []
    minutes: list[int] = []
    for task in tasks:
        cap = 25 if task.remaining is None else min(25, task.remaining)
        if cap <= 0:
            continue
        minimum = min(10, cap)
        if selected and remaining < minimum:
            break
        selected.append(task)
        caps.append(cap)
        minutes.append(min(minimum, remaining))
        remaining -= minutes[-1]
        if not remaining or len(selected) == 3:
            break
    # Only three blocks of up to 25 minutes, with stable priority for ties.
    while remaining:
        available = [i for i, limit in enumerate(caps) if minutes[i] < limit]
        if not available:
            break
        minutes[min(available, key=minutes.__getitem__)] += 1
        remaining -= 1
    return list(zip(selected, minutes))


def _schema(conn: sqlite3.Connection) -> None:
    conn.execute("""CREATE TABLE IF NOT EXISTS day_budgets (
        day TEXT PRIMARY KEY, total INTEGER NOT NULL, it INTEGER NOT NULL,
        piano INTEGER NOT NULL, vocal INTEGER NOT NULL)""")
    conn.execute("CREATE TABLE IF NOT EXISTS week_goals (week TEXT PRIMARY KEY, goal TEXT NOT NULL)")


def week_start(day: date) -> str:
    return (day - timedelta(days=day.weekday())).isoformat()


def load_plan(path: Path, day: date) -> tuple[Budget, str]:
    with closing(sqlite3.connect(path)) as conn:
        _schema(conn)
        row = conn.execute("SELECT total,it,piano,vocal FROM day_budgets WHERE day=?", (day.isoformat(),)).fetchone()
        goal = conn.execute("SELECT goal FROM week_goals WHERE week=?", (week_start(day),)).fetchone()
        budget = Budget(*row) if row else Budget()
        if row is None and conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='first_session'").fetchone():
            profile = conn.execute("SELECT value FROM first_session WHERE key='minutes'").fetchone()
            if profile and profile[0].isascii() and profile[0].isdigit() and len(profile[0]) <= 3:
                minutes = int(profile[0])
                if 1 <= minutes <= 240:
                    budget = Budget(minutes, 0, 0, 0)
        return budget, goal[0] if goal else ""


def save_plan(path: Path, day: date, budget: Budget, goal: str) -> None:
    budget.validate()
    if len(goal) > 500:
        raise ValueError("Mục tiêu tuần dài tối đa 500 ký tự.")
    with closing(sqlite3.connect(path)) as conn, conn:
        _schema(conn)
        conn.execute("INSERT OR REPLACE INTO day_budgets VALUES(?,?,?,?,?)",
                     (day.isoformat(), budget.total, budget.it, budget.piano, budget.vocal))
        conn.execute("INSERT OR REPLACE INTO week_goals VALUES(?,?)", (week_start(day), goal.strip()))
