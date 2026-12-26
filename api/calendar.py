"""V1 study calendar, minute attribution, budgets and weekly targets."""
from dataclasses import asdict
from datetime import date,datetime
from pathlib import Path
from pydantic import Field

from coach import planner, weekly, weekly_goals as goals, daily_practice
from coach.weekly import LOCAL_ZONE
from .classroom import Model


class Plan(Model):
    total: int
    it: int
    piano: int
    vocal: int
    goal: str=Field(max_length=500)


class Target(Model):
    minutes:int
    active:int
    ear:int
    quiz:int
    exports:int


class SaveTarget(Model):
    target: Target
    expected: Target


class Day(Model):
    date: str
    budget: int | None
    actual: int | None
    note: str
    exports: list[str]


class Measure(Model):
    label: str
    recorded: int
    target: int
    available: int


class Block(Model):
    skill: str
    minutes: int
    action: str
    reason: str


class Calendar(Model):
    selected: str
    today: str
    plan: Plan
    target: Target
    measures: list[Measure]
    month: list[Day]
    week: list[Day]
    blocks: list[Block]
    reviews: list[str]
    free: int


class Journal(Model):
    actual: int = Field(ge=0,le=1440)
    note: str = Field(max_length=2000)
    expected: int | None
    expected_note: str


def selected(raw: str) -> date:
    day=date.fromisoformat(raw) if raw else datetime.now(LOCAL_ZONE).date()
    if not 1900<=day.year<=9998:
        raise ValueError
    return day


def calendar(path: Path,raw: str) -> Calendar:
    day=selected(raw)
    today=datetime.now(LOCAL_ZONE).date()
    budget,goal=planner.load_plan(path,day)
    plan=daily_practice.daily_practice(path,day,budget)
    report=goals.review(path,day,today)
    def convert(row: weekly.StudyDay) -> Day:
        return Day(date=row.day.isoformat(),budget=row.budget.production if row.budget else None,
                   actual=row.actual,note=row.note,exports=[f"{p} / {v}" for p,v in row.exports])
    return Calendar(selected=day.isoformat(),today=today.isoformat(),plan=Plan(**asdict(budget),goal=goal),
                    target=Target(**asdict(report.target)),measures=[Measure(**asdict(m)) for m in report.measures],
                    week=list(map(convert,weekly.week(path,day))),month=list(map(convert,weekly.month(path,day))),
                    blocks=[Block(skill=t.skill,minutes=m,action=t.action,reason=t.reason) for t,m in plan.lessons],
                    reviews=[topic for _,topic in plan.reviews],free=plan.free)


def save_plan(path: Path,raw: str,item: Plan) -> None:
    planner.save_plan(path,selected(raw),planner.Budget(item.total,item.it,item.piano,item.vocal),item.goal)


def save_target(path: Path,raw: str,item: SaveTarget) -> None:
    goals.save(path,selected(raw),goals.Targets(**item.target.model_dump()),goals.Targets(**item.expected.model_dump()))


def journal(path: Path,raw: str,item: Journal) -> None:
    day=selected(raw)
    if day>datetime.now(LOCAL_ZONE).date():
        raise ValueError
    weekly.record_day(path,day,item.actual,item.note,expected=(item.expected,item.expected_note))


def csv(path: Path,raw: str) -> bytes:
    return goals.summary_csv(goals.history(path,selected(raw),datetime.now(LOCAL_ZONE).date()))
