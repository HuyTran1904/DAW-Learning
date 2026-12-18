"""Versioned knowledge checks independent of practice and mastery records."""
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

from .history import database
from .weekly import LOCAL_ZONE


@dataclass(frozen=True)
class Check:
    skill: str
    minutes: int
    demo: str
    question: str
    answer: str
    alternative: str
    explanation: str


def load_checks() -> dict[str, Check]:
    with Path(__file__).with_name("lesson_checks.tsv").open(encoding="utf-8-sig", newline="") as source:
        checks = {}
        for row in csv.DictReader(source, delimiter="\t"):
            row["minutes"] = int(row["minutes"])
            check = Check(**row)
            if check.skill in checks:
                raise ValueError(f"Trùng bài: {check.skill}")
            checks[check.skill] = check
        return checks


CHECKS = load_checks()


@dataclass(frozen=True)
class Guide:
    skill: str
    theory: str
    example: str
    mistake: str


def load_guides() -> dict[str, Guide]:
    with Path(__file__).with_name("lesson_guides.tsv").open(encoding="utf-8-sig", newline="") as source:
        guides = {}
        for row in csv.DictReader(source, delimiter="\t"):
            guide = Guide(**row)
            if guide.skill in guides or not all(value and value.strip() for value in row.values()):
                raise ValueError(f"Hướng dẫn thiếu hoặc trùng cho bài {guide.skill}")
            guides[guide.skill] = guide
        if guides.keys() != CHECKS.keys():
            raise ValueError("Danh sách hướng dẫn và bài kiểm tra chưa khớp.")
        return guides


LESSON_GUIDES = load_guides()
SCHEMA = """CREATE TABLE IF NOT EXISTS lesson_checks (
    skill TEXT NOT NULL, revision INTEGER NOT NULL, choice TEXT NOT NULL,
    PRIMARY KEY(skill, revision))"""
REVISION = 1


def responses(path: Path) -> dict[str, str]:
    with database(path) as conn:
        conn.execute(SCHEMA)
        return dict(conn.execute("SELECT skill,choice FROM lesson_checks WHERE revision=?", (REVISION,)))


def needs_review(path: Path) -> set[str]:
    return {skill for skill, choice in responses(path).items()
            if skill in CHECKS and choice != CHECKS[skill].answer}


DAY_SCHEMA = """CREATE TABLE IF NOT EXISTS quiz_days (
    skill TEXT NOT NULL, revision INTEGER NOT NULL, day TEXT NOT NULL,
    had_error INTEGER NOT NULL CHECK(had_error IN (0,1)),
    last_correct INTEGER NOT NULL CHECK(last_correct IN (0,1)),
    PRIMARY KEY(skill, revision, day))"""
INTERVALS = (2, 4, 7, 14)


@dataclass(frozen=True)
class Review:
    last: date
    due: date
    stage: int
    days: int


def review_schedule(path: Path) -> dict[str, Review]:
    """Early correct attempts do not defer a review. A correction counts once per day."""
    result: dict[str, Review] = {}
    with database(path) as conn:
        conn.execute(DAY_SCHEMA)
        for skill, raw, missed, correct in conn.execute(
                "SELECT skill,day,had_error,last_correct FROM quiz_days WHERE revision=? ORDER BY skill,day",
                (REVISION,)):
            if skill not in CHECKS:
                continue
            day = date.fromisoformat(raw)
            old = result.get(skill)
            if missed:
                stage = 0
                due = day + timedelta(days=int(correct))
            elif old and day < old.due:
                stage, due = old.stage, old.due
            else:
                stage = min(len(INTERVALS), old.stage + 1 if old else 1)
                due = day + timedelta(days=INTERVALS[stage - 1])
            result[skill] = Review(day, due, stage, old.days + 1 if old else 1)
    return result


def due_quizzes(path: Path, day: date) -> dict[str, date]:
    return {skill: review.due for skill, review in review_schedule(path).items() if review.due <= day}


def save_response(path: Path, skill: str, choice: str, *, day: date | None = None) -> None:
    check = CHECKS[skill]
    if choice not in (check.answer, check.alternative):
        raise ValueError("Đáp án chưa hợp lệ.")
    with database(path) as conn:
        conn.execute(SCHEMA)
        conn.execute(DAY_SCHEMA)
        today = day or datetime.now(LOCAL_ZONE).date()
        correct = int(choice == check.answer)
        conn.execute("""INSERT INTO quiz_days VALUES(?,?,?,?,?)
            ON CONFLICT(skill,revision,day) DO UPDATE SET
            had_error=max(had_error,excluded.had_error),last_correct=excluded.last_correct""",
                     (skill, REVISION, today.isoformat(), 1 - correct, correct))
        conn.execute("INSERT OR REPLACE INTO lesson_checks VALUES(?,?,?)", (skill, REVISION, choice))
