"""Reward only checked work. Call inside the attempt's write transaction."""
from datetime import date, timedelta
import sqlite3

from pydantic import BaseModel

from coach.lesson_checks import INTERVALS
from .quests import eq_counts


def exercise_key(name: str, content: int) -> str:
    return f"{name}/{content}"


CLAP = exercise_key("clap", 1)


def clap_passed(db: sqlite3.Connection, day: str | None = None) -> bool:
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='classroom_practice'").fetchone():
        return False
    return bool(db.execute("""SELECT 1 FROM classroom_practice
        WHERE exercise=? AND passed=1 AND (? IS NULL OR day=?) LIMIT 1""",
        (CLAP, day, day)).fetchone())


class Award(BaseModel):
    day: str
    reason: str
    xp: int


class Summary(BaseModel):
    total: int
    streak: int
    best: int
    awards: list[Award]
    achievements: list[str]
    review: str | None
    days: int
    clap_today: bool
    eq_today: int
    eq_correct: int
    eq_total: int
    review_due: bool


def schema(db: sqlite3.Connection) -> None:
    db.execute("""CREATE TABLE IF NOT EXISTS classroom_practice(
        attempt TEXT PRIMARY KEY REFERENCES classroom_attempts(id),
        day TEXT NOT NULL, exercise TEXT NOT NULL, passed INTEGER NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS classroom_xp(
        business_key TEXT PRIMARY KEY, attempt TEXT NOT NULL REFERENCES classroom_practice(attempt),
        reason TEXT NOT NULL, xp INTEGER NOT NULL CHECK(xp>0))""")
    db.execute("""CREATE TABLE IF NOT EXISTS classroom_schedule(
        exercise TEXT PRIMARY KEY, due TEXT NOT NULL, stage INTEGER NOT NULL)""")


def grant(db: sqlite3.Connection, attempt: str, exercise: str, day: date,
          passed: bool, points: int = 5) -> int:
    db.execute("INSERT INTO classroom_practice VALUES(?,?,?,?)",
               (attempt,day.isoformat(),exercise,passed))
    awards = {"first":"Lần đầu thực hành"}
    if passed:
        awards["goal"]="Lần đầu đạt mục tiêu"
        scheduled = db.execute("SELECT due,stage FROM classroom_schedule WHERE exercise=?",
                               (exercise,)).fetchone()
        if not scheduled or scheduled[0] <= day.isoformat():
            stage = 0
            if scheduled:
                awards["review/"+scheduled[0]]="Ôn đúng lịch"
                stage=min(scheduled[1]+1,len(INTERVALS)-1)
            due = day + timedelta(days=INTERVALS[stage])
            db.execute("INSERT OR REPLACE INTO classroom_schedule VALUES(?,?,?)",
                       (exercise,due.isoformat(),stage))
    gained = 0
    for name, reason in awards.items():
        cursor = db.execute("""INSERT INTO classroom_xp VALUES(?,?,?,?)
                                ON CONFLICT(business_key) DO NOTHING""",
                            (exercise+"/"+name,attempt,reason,points))
        gained += points*cursor.rowcount
    return gained


def summary(db: sqlite3.Connection, today: date) -> Summary:
    days = [date.fromisoformat(row[0]) for row in db.execute(
        "SELECT DISTINCT day FROM classroom_practice WHERE day<=? ORDER BY day",(today.isoformat(),))]
    streak = best = 0
    for index, day in enumerate(days):
        streak = streak+1 if index and (day-days[index-1]).days == 1 else 1
        best=max(streak,best)
    if days and (today-days[-1]).days>1:
        streak=0
    awards=[Award(day=day,reason=reason,xp=xp) for day,reason,xp in db.execute(
        """SELECT p.day,x.reason,x.xp FROM classroom_xp x JOIN classroom_practice p
           ON p.attempt=x.attempt ORDER BY x.rowid DESC""")]
    achievements=[]
    if days:
        achievements.append("Thực hành lần đầu")
    if best>=3:
        achievements.append("Ba ngày liên tiếp")
    if clap_passed(db):
        achievements.append("Sửa đúng clap")
    if any(a.reason=="Ôn đúng lịch" for a in awards):
        achievements.append("Trở lại đúng hẹn")
    schedule=db.execute("SELECT due FROM classroom_schedule WHERE exercise=?", (CLAP,)).fetchone()
    total, correct, count, _ = eq_counts(db, today.isoformat())
    return Summary(eq_today=min(3,count), eq_correct=correct, eq_total=total,
                   review_due=bool(schedule and schedule[0]<=today.isoformat()),
                   clap_today=clap_passed(db,today.isoformat()),total=sum(a.xp for a in awards),streak=streak,best=best,awards=awards,
                   achievements=achievements,review=schedule[0] if schedule else None,days=len(days))
