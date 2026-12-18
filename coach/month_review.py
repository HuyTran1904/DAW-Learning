"""Calendar-month evidence from existing local records, without storing audio."""
from calendar import monthrange
from dataclasses import asdict, dataclass
from datetime import date, timedelta
import json
from pathlib import Path

from .ear_training import SCHEMA, TOPICS
from .history import database
from .imitation import LESSONS
from .lesson_checks import CHECKS, DAY_SCHEMA, REVISION
from .weekly import study_days, utc_start


@dataclass(frozen=True)
class Activity:
    start: date
    end: date
    logged_days: int
    minutes: int | None
    exports: int


@dataclass(frozen=True)
class Evidence:
    kind: str
    topic: str
    level: int | None
    previous_days: int
    previous_passed: int
    days: int
    passed: int
    recovered: int
    last: date | None
    unresolved: bool

    @property
    def skill(self) -> str:
        if self.kind == "quiz":
            return self.topic
        if self.kind == "performance":
            return LESSONS[self.topic]
        return TOPICS[self.topic].lesson


@dataclass(frozen=True)
class MonthReview:
    previous: Activity
    current: Activity
    rows: tuple[Evidence, ...]

    def suggestions(self) -> list[Evidence]:
        # Revisit only the latest level tried per topic. Break same-day ties by trial order.
        return sorted((r for r in self.rows if r.unresolved),
                      key=lambda r: (-r.last.toordinal() if r.last else 0, r.topic))

    def download(self) -> bytes:
        return json.dumps({"format": "learning-month/1", **asdict(self)}, ensure_ascii=False,
                          indent=2, default=date.isoformat).encode()


def _activity(path: Path, start: date, end: date) -> Activity:
    days = study_days(path, start, (end-start).days+1)
    minutes = [d.actual for d in days if d.actual is not None]
    return Activity(start, end, len(minutes), sum(minutes) if minutes else None,
                    sum(len(d.exports) for d in days))


def month_review(path: Path, selected: date, today: date) -> MonthReview | None:
    start = selected.replace(day=1)
    if start > today:
        return None
    end = min(start.replace(day=monthrange(start.year, start.month)[1]), today)
    prior_end = start-timedelta(days=1)
    if end.day < monthrange(start.year, start.month)[1]:
        prior_end = prior_end.replace(day=min(end.day, prior_end.day))
    prior = prior_end.replace(day=1)
    previous = _activity(path, prior, prior_end)
    current = _activity(path, start, end)
    # Each record is a distinct study day. Repeated attempts cannot inflate the count.
    grouped: dict[tuple[str, str, int | None], list[tuple[date, bool, bool]]] = {}
    latest: dict[tuple[str, str], tuple[int | None, bool]] = {}
    with database(path) as conn:
        conn.execute(DAY_SCHEMA)
        conn.execute(SCHEMA)
        for skill, day, missed, final in conn.execute("""
            SELECT skill,day,had_error,last_correct FROM quiz_days
            WHERE revision=? AND (day BETWEEN ? AND ? OR day BETWEEN ? AND ?) ORDER BY day
        """, (REVISION, prior.isoformat(), prior_end.isoformat(), start.isoformat(), end.isoformat())):
            if skill not in CHECKS:
                continue
            try:
                when = date.fromisoformat(day)
            except ValueError:
                continue
            grouped.setdefault(("quiz", skill, None), []).append((when, not missed, bool(final)))
            if when >= start:
                latest["quiz", skill] = (None, bool(final))
        attempts = conn.execute("""
            SELECT topic,level,date(saved,'+7 hours'),answer=correct FROM ear_attempts
            WHERE (saved>=? AND saved<?) OR (saved>=? AND saved<?)
            ORDER BY saved,trial
        """, (utc_start(prior), utc_start(prior_end+timedelta(days=1)),
              utc_start(start), utc_start(end+timedelta(days=1))))
        for topic, level, day, passed in attempts:
            if not day or level not in (0, 1, 2) or (topic not in TOPICS and topic not in LESSONS):
                continue
            kind = "performance" if topic in LESSONS else "ear"
            when = date.fromisoformat(day)
            history = grouped.setdefault((kind, topic, level+1), [])
            first = history.pop()[1] if history and history[-1][0] == when else bool(passed)
            history.append((when, first, bool(passed)))
            if when >= start:
                latest[kind, topic] = (level+1, bool(passed))
    rows = []
    for (kind, topic, level), history in sorted(grouped.items()):
        old = [r for r in history if r[0] < start]
        new = [r for r in history if r[0] >= start]
        rows.append(Evidence(kind, topic, level, len(old), sum(r[1] for r in old),
                             len(new), sum(r[1] for r in new),
                             sum(not first and final for _, first, final in new),
                             new[-1][0] if new else None, latest.get((kind, topic)) == (level, False)))
    return MonthReview(previous, current, tuple(rows))
