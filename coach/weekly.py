"""Join local study dates with UTC-stamped exports for a seven-day review."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import sqlite3

from .history import database
from .planner import Budget, week_start, _schema as planner_schema


LOCAL_ZONE = timezone(timedelta(hours=7))


@dataclass(frozen=True)
class StudyDay:
    day: date
    budget: Budget | None
    actual: int | None
    note: str
    exports: tuple[tuple[str, str], ...]


def _schema(conn: sqlite3.Connection) -> None:
    conn.execute("""CREATE TABLE IF NOT EXISTS practice_days (
        day TEXT PRIMARY KEY, actual INTEGER NOT NULL, note TEXT NOT NULL)""")


def record_day(path: Path, day: date, minutes: int | None, note: str) -> None:
    if minutes is not None and (type(minutes) is not int or not 0 <= minutes <= 1440):
        raise ValueError("Số phút thực hành phải trong khoảng từ 0 đến 1440.")
    if len(note) > 2000 or (minutes is None and note.strip()):
        raise ValueError("Nhập số phút cùng ghi chú tối đa 2.000 ký tự.")
    with database(path) as conn:
        _schema(conn)
        if minutes is None:
            conn.execute("DELETE FROM practice_days WHERE day=?", (day.isoformat(),))
        else:
            conn.execute("INSERT OR REPLACE INTO practice_days VALUES(?,?,?)", (day.isoformat(), minutes, note.strip()))


def week(path: Path, selected: date) -> list[StudyDay]:
    monday = date.fromisoformat(week_start(selected))
    days = [monday + timedelta(days=i) for i in range(7)]
    end = monday + timedelta(days=7)
    bounds = (monday.isoformat(), end.isoformat())
    def utc_start(d: date) -> str:
        return datetime.combine(d, datetime.min.time(), LOCAL_ZONE).astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    with database(path) as conn:
        planner_schema(conn)
        _schema(conn)
        budgets = {d: Budget(*values) for d, *values in conn.execute(
            "SELECT day,total,it,piano,vocal FROM day_budgets WHERE day>=? AND day<?", bounds)}
        logs = {d: (minutes, note) for d, minutes, note in conn.execute(
            "SELECT day,actual,note FROM practice_days WHERE day>=? AND day<?", bounds)}
        exports: dict[str, list] = {}
        for d, project, version in conn.execute("""SELECT date(saved, '+7 hours'),project,version
                FROM versions WHERE saved>=? AND saved<? ORDER BY saved,id""", (utc_start(monday), utc_start(end))):
            exports.setdefault(d, []).append((project, version))
    return [StudyDay(d, budgets.get(d.isoformat()), *logs.get(d.isoformat(), (None, "")),
                     tuple(exports.get(d.isoformat(), []))) for d in days]
