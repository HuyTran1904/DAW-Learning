"""Join local study dates with UTC-stamped exports for a seven-day review."""
from dataclasses import dataclass
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import sqlite3

from .history import database
from .curriculum import BY_ID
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
    conn.execute("""CREATE TABLE IF NOT EXISTS lesson_minutes (
        day TEXT NOT NULL REFERENCES practice_days(day), skill TEXT NOT NULL,
        minutes INTEGER NOT NULL CHECK(minutes BETWEEN 1 AND 1440),
        PRIMARY KEY(day, skill))""")


def _assigned(conn: sqlite3.Connection, day: date) -> dict[str, int]:
    return dict(conn.execute("SELECT skill,minutes FROM lesson_minutes WHERE day=? ORDER BY skill",
                             (day.isoformat(),)))


def assigned(path: Path, day: date) -> dict[str, int]:
    with database(path) as conn:
        _schema(conn)
        return _assigned(conn, day)


def recent_minutes(path: Path, through: date) -> dict[str, int]:
    """Only explicitly attributed minutes in the last seven local days."""
    with database(path) as conn:
        _schema(conn)
        return dict(conn.execute("""SELECT skill,SUM(minutes) FROM lesson_minutes
            WHERE day BETWEEN ? AND ? GROUP BY skill ORDER BY skill""",
            ((through-timedelta(days=6)).isoformat(), through.isoformat())))


def assign(path: Path, day: date, skill: str, minutes: int, expected: dict[str, int],
           expected_total: int) -> None:
    """Assign or release part of a day already logged. Never increase the day total."""
    if skill not in BY_ID or type(minutes) is not int or not 0 <= minutes <= 1440:
        raise ValueError("Chọn bài có trong giáo trình và số phút từ 0 đến 1440.")
    with database(path) as conn:
        _schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT actual FROM practice_days WHERE day=?", (day.isoformat(),)).fetchone()
        current = _assigned(conn, day)
        if row != (expected_total,) or current != expected:
            raise ValueError("Nhật ký đã thay đổi. Kiểm tra phân bổ mới trước khi lưu.")
        if sum(current.values()) - current.get(skill, 0) + minutes > expected_total:
            raise ValueError("Tổng phút gắn với bài vượt thời gian đã ghi trong ngày.")
        if minutes:
            conn.execute("""INSERT INTO lesson_minutes(day,skill,minutes) VALUES(?,?,?)
                ON CONFLICT(day,skill) DO UPDATE SET minutes=excluded.minutes""",
                (day.isoformat(), skill, minutes))
        else:
            conn.execute("DELETE FROM lesson_minutes WHERE day=? AND skill=?", (day.isoformat(), skill))


def validate_lesson_minutes(conn: sqlite3.Connection) -> None:
    totals: dict[str, int] = {}
    for stamp, skill, minutes, actual in conn.execute("""SELECT l.day,l.skill,l.minutes,p.actual
            FROM lesson_minutes l LEFT JOIN practice_days p ON p.day=l.day"""):
        if (not isinstance(stamp, str) or date.fromisoformat(stamp).isoformat() != stamp or skill not in BY_ID
                or type(minutes) is not int or minutes <= 0 or type(actual) is not int or actual > 1440):
            raise ValueError("Dữ liệu thời gian theo bài không hợp lệ.")
        totals[stamp] = totals.get(stamp, 0) + minutes
        if totals[stamp] > actual:
            raise ValueError("Thời gian theo bài vượt nhật ký ngày.")


def logged_minutes(path: Path, day: date) -> int | None:
    with database(path) as conn:
        _schema(conn)
        row = conn.execute("SELECT actual FROM practice_days WHERE day=?", (day.isoformat(),)).fetchone()
        return row[0] if row else None


def add_minutes(path: Path, day: date, minutes: int, expected: int | None, *, skill: str = "") -> int:
    """Append a completed session to a day without changing its journal text."""
    if skill and skill not in BY_ID:
        raise ValueError("Chọn bài có trong giáo trình.")
    if type(minutes) is not int or not 1 <= minutes <= 1440:
        raise ValueError("Nhập số phút đã học từ 1 đến 1440.")
    with database(path) as conn:
        _schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT actual FROM practice_days WHERE day=?", (day.isoformat(),)).fetchone()
        actual = row[0] if row else None
        if actual != expected:
            raise ValueError("Nhật ký đã thay đổi. Kiểm tra tổng mới trước khi ghi thêm.")
        total = (actual or 0) + minutes
        if total > 1440:
            raise ValueError("Tổng thời gian trong ngày vượt 1440 phút.")
        conn.execute("""INSERT INTO practice_days(day,actual,note) VALUES(?,?,'')
                        ON CONFLICT(day) DO UPDATE SET actual=excluded.actual""", (day.isoformat(), total))
        if skill:
            conn.execute("""INSERT INTO lesson_minutes(day,skill,minutes) VALUES(?,?,?)
                ON CONFLICT(day,skill) DO UPDATE SET minutes=lesson_minutes.minutes+excluded.minutes""",
                (day.isoformat(), skill, minutes))
        return total


def record_day(path: Path, day: date, minutes: int | None, note: str, *,
               expected: tuple[int | None, str] | None = None) -> None:
    if minutes is not None and (type(minutes) is not int or not 0 <= minutes <= 1440):
        raise ValueError("Số phút thực hành phải trong khoảng từ 0 đến 1440.")
    if len(note) > 2000 or (minutes is None and note.strip()):
        raise ValueError("Nhập số phút cùng ghi chú tối đa 2.000 ký tự.")
    with database(path) as conn:
        _schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        if expected is not None:
            current = conn.execute("SELECT actual,note FROM practice_days WHERE day=?", (day.isoformat(),)).fetchone()
            if (current or (None, "")) != expected:
                raise ValueError("Nhật ký đã thay đổi. Mở lại trước khi ghi.")
        if sum(_assigned(conn, day).values()) > (minutes or 0):
            raise ValueError("Giảm số phút đã gắn với bài trước khi giảm hoặc xóa tổng nhật ký.")
        if minutes is None:
            conn.execute("DELETE FROM practice_days WHERE day=?", (day.isoformat(),))
        else:
            conn.execute("""INSERT INTO practice_days(day,actual,note) VALUES(?,?,?)
                ON CONFLICT(day) DO UPDATE SET actual=excluded.actual,note=excluded.note""",
                (day.isoformat(), minutes, note.strip()))


def week(path: Path, selected: date) -> list[StudyDay]:
    monday = date.fromisoformat(week_start(selected))
    return study_days(path, monday, 7)


def month(path: Path, selected: date) -> list[StudyDay]:
    return study_days(path, selected.replace(day=1), monthrange(selected.year, selected.month)[1])


def utc_start(day: date) -> str:
    return datetime.combine(day, datetime.min.time(), LOCAL_ZONE).astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def study_days(path: Path, start: date, count: int) -> list[StudyDay]:
    days = [start + timedelta(days=i) for i in range(count)]
    end = start + timedelta(days=count)
    bounds = (start.isoformat(), end.isoformat())
    with database(path) as conn:
        planner_schema(conn)
        _schema(conn)
        budgets = {d: Budget(*values) for d, *values in conn.execute(
            "SELECT day,total,it,piano,vocal FROM day_budgets WHERE day>=? AND day<?", bounds)}
        logs = {d: (minutes, note) for d, minutes, note in conn.execute(
            "SELECT day,actual,note FROM practice_days WHERE day>=? AND day<?", bounds)}
        exports: dict[str, list] = {}
        for d, project, version in conn.execute("""SELECT date(saved, '+7 hours'),project,version
                FROM versions WHERE saved>=? AND saved<? ORDER BY saved,id""", (utc_start(start), utc_start(end))):
            exports.setdefault(d, []).append((project, version))
    return [StudyDay(d, budgets.get(d.isoformat()), *logs.get(d.isoformat(), (None, "")),
                     tuple(exports.get(d.isoformat(), []))) for d in days]
