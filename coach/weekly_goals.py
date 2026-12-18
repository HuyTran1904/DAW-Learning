"""Weekly activity goals from dated records. Never grants skill or mastery credit."""
import csv
from dataclasses import astuple, dataclass, replace
from datetime import date, timedelta
from io import StringIO
from pathlib import Path
import sqlite3

from .ear_training import SCHEMA as EAR_SCHEMA, TOPICS
from .history import database
from .imitation import LESSONS
from .lesson_checks import CHECKS, DAY_SCHEMA, REVISION
from .planner import week_start
from .weekly import utc_start, week

LABELS = ("Phút Production", "Ngày thực học", "Ngày luyện tai", "Ngày làm quiz", "Ngày lưu bản xuất")
SCHEMA = """CREATE TABLE IF NOT EXISTS weekly_targets (
    monday TEXT PRIMARY KEY NOT NULL,
    minutes INTEGER NOT NULL CHECK(minutes BETWEEN 0 AND 10080),
    active INTEGER NOT NULL CHECK(active BETWEEN 0 AND 7),
    ear INTEGER NOT NULL CHECK(ear BETWEEN 0 AND 7),
    quiz INTEGER NOT NULL CHECK(quiz BETWEEN 0 AND 7),
    exports INTEGER NOT NULL CHECK(exports BETWEEN 0 AND 7))"""


@dataclass(frozen=True)
class Targets:
    minutes: int = 0
    active: int = 0
    ear: int = 0
    quiz: int = 0
    exports: int = 0

    def validate(self) -> None:
        for label, value, limit in zip(LABELS, astuple(self), (10080, 7, 7, 7, 7)):
            if type(value) is not int or not 0 <= value <= limit:
                raise ValueError(f"{label} cần là số nguyên từ 0 đến {limit}.")


@dataclass(frozen=True)
class Day:
    day: date
    budget: int | None
    logged: int | None
    ear: bool
    quiz: bool
    exported: bool


@dataclass(frozen=True)
class Measure:
    label: str
    target: int
    recorded: int
    available: int

    @property
    def missing(self) -> int:
        return max(0, self.target-self.recorded)

    @property
    def shortfall(self) -> int:
        return max(0, self.missing-self.available)


@dataclass(frozen=True)
class Review:
    monday: date
    today: date
    target: Targets
    days: tuple[Day, ...]

    @property
    def measures(self) -> tuple[Measure, ...]:
        recorded = [d for d in self.days if d.day <= self.today]
        remaining = [d for d in self.days if d.day >= self.today]
        values = (sum(d.logged or 0 for d in recorded), sum(bool(d.logged) for d in recorded),
                  sum(d.ear for d in recorded), sum(d.quiz for d in recorded), sum(d.exported for d in recorded))
        # Only saved Production budgets can support an estimate of remaining minutes.
        available = (sum(max(0, (d.budget or 0)-(d.logged or 0)) for d in remaining),
                     sum(not d.logged and bool(d.budget) for d in remaining),
                     sum(not d.ear for d in remaining), sum(not d.quiz for d in remaining),
                     sum(not d.exported for d in remaining))
        return tuple(Measure(*row) for row in zip(LABELS, astuple(self.target), values, available) if row[1])

    def suggested(self) -> dict[date, int]:
        """Spread remaining minutes evenly within saved caps, prioritizing unpractised days."""
        room = {d.day: max(0, (d.budget or 0)-(d.logged or 0)) for d in self.days if d.day >= self.today}
        result = dict.fromkeys(room, 0)
        missing = {m.label: m.missing for m in self.measures}
        left = min(missing.get(LABELS[0], 0), sum(room.values()))
        fresh = [d.day for d in self.days if d.day in room and room[d.day] and not d.logged]
        for day in fresh[:missing.get(LABELS[1], 0)]:
            if not left:
                break
            result[day] += 1
            left -= 1
        while left:
            open_days = [day for day in room if result[day] < room[day]]
            chunk = max(1, left//len(open_days))
            for day in open_days:
                extra = min(room[day]-result[day], chunk, left)
                result[day] += extra
                left -= extra
        return result


def _read(conn: sqlite3.Connection, monday: str) -> Targets:
    row = conn.execute("SELECT minutes,active,ear,quiz,exports FROM weekly_targets WHERE monday=?", (monday,)).fetchone()
    target = Targets(*row) if row else Targets()
    target.validate()
    return target


def load(path: Path, day: date) -> Targets:
    with database(path) as conn:
        conn.execute(SCHEMA)
        return _read(conn, week_start(day))


def save(path: Path, day: date, target: Targets, expected: Targets) -> None:
    target.validate()
    monday = week_start(day)
    with database(path) as conn:
        conn.execute(SCHEMA)
        conn.execute("BEGIN IMMEDIATE")
        if _read(conn, monday) != expected:
            raise ValueError("Chỉ tiêu đã thay đổi ở nơi khác. Tải lại trước khi lưu.")
        if target == Targets():
            conn.execute("DELETE FROM weekly_targets WHERE monday=?", (monday,))
        else:
            conn.execute("""INSERT INTO weekly_targets(monday,minutes,active,ear,quiz,exports) VALUES(?,?,?,?,?,?)
                ON CONFLICT(monday) DO UPDATE SET minutes=excluded.minutes,active=excluded.active,
                ear=excluded.ear,quiz=excluded.quiz,exports=excluded.exports""", (monday, *astuple(target)))


def validate_records(conn: sqlite3.Connection) -> None:
    for stamp, *values in conn.execute("SELECT monday,minutes,active,ear,quiz,exports FROM weekly_targets"):
        if not isinstance(stamp, str) or week_start(date.fromisoformat(stamp)) != stamp:
            raise ValueError("Chỉ tiêu cần gắn với ngày thứ Hai đầu tuần.")
        Targets(*values).validate()


def review(path: Path, day: date, today: date) -> Review:
    target = load(path, day)
    days = week(path, day)
    start, stop = days[0].day, days[-1].day + timedelta(days=1)
    with database(path) as conn:
        conn.execute(EAR_SCHEMA)
        conn.execute(DAY_SCHEMA)
        ear = {stamp for stamp, topic in conn.execute(
            """SELECT DISTINCT date(saved,'+7 hours'),topic FROM ear_attempts
               WHERE saved>=? AND saved<?""", (utc_start(start), utc_start(stop)))
               if topic in TOPICS or topic in LESSONS}
        quiz = {stamp for stamp, skill in conn.execute(
            "SELECT day,skill FROM quiz_days WHERE revision=? AND day>=? AND day<?",
            (REVISION, start.isoformat(), stop.isoformat())) if skill in CHECKS}
    return Review(start, today, target, tuple(
        Day(d.day, d.budget.production if d.budget else None,
            d.actual if d.day <= today else None, d.day <= today and d.day.isoformat() in ear,
            d.day <= today and d.day.isoformat() in quiz, d.day <= today and bool(d.exports)) for d in days))


def history(path: Path, day: date, today: date, count: int = 8) -> list[Review]:
    if not 1 <= count <= 52:
        raise ValueError("Chọn từ 1 đến 52 tuần.")
    end = date.fromisoformat(week_start(day))
    first = end - timedelta(weeks=count-1)
    with database(path) as conn:
        conn.execute(SCHEMA)
        stamps = conn.execute("SELECT monday FROM weekly_targets WHERE monday BETWEEN ? AND ? ORDER BY monday DESC",
                              (first.isoformat(), end.isoformat())).fetchall()
    return [review(path, date.fromisoformat(row[0]), today) for row in stamps]


def summary_csv(rows: list[Review]) -> bytes:
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["Đầu tuần", "Tính đến", "Chỉ tiêu", "Mục tiêu", "Đã ghi", "Còn thiếu"])
    for item in rows:
        for m in item.measures:
            writer.writerow([item.monday, min(item.today, item.days[-1].day), m.label, m.target, m.recorded, m.missing])
    return output.getvalue().encode("utf-8-sig")


def preview(path: Path, draft: dict[date, int], today: date) -> list[Review]:
    """Overlay draft Production minutes on each touched calendar week without saving them."""
    if any(type(value) is not int or not 0 <= value <= 1440 for value in draft.values()):
        raise ValueError("Quỹ Production cần từ 0 đến 1440 phút mỗi ngày.")
    rows = []
    for monday in sorted({date.fromisoformat(week_start(day)) for day in draft}):
        if monday + timedelta(days=6) < today:
            continue
        target = load(path, monday)
        if not (target.active or target.minutes):
            continue
        original = review(path, monday, today)
        days = tuple(replace(d, budget=draft.get(d.day, d.budget)) for d in original.days)
        rows.append(replace(original, days=days))
    return rows
