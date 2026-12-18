"""Select a short interleaved listening session from existing per-topic evidence."""
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .ear_training import CHOICES, SCHEMA, TOPICS, attempt_history, difficulty, due_reviews
from .history import database


@dataclass(frozen=True)
class Item:
    topic: str
    reason: str


@dataclass(frozen=True)
class Question:
    topic: str
    index: int
    level: int


@dataclass(frozen=True)
class Answer:
    question: Question
    selected: int
    correct: int


def next_question(path: Path, topic: str) -> Question:
    history = attempt_history(path, topic)
    level = difficulty(list(history.values())) if topic != "Hòa âm" else 0
    return Question(topic, max(history, default=-1) + 1, level)


def plan(path: Path, today: date) -> tuple[Item, ...]:
    """Use only multiple-choice attempts. Singing and tapping have their own workflow."""
    due = {topic: day for day, topic in due_reviews(path, today)}
    with database(path) as conn:
        conn.execute(SCHEMA)
        rows = conn.execute("""
            SELECT e.topic, totals.n, e.answer != e.correct FROM ear_attempts e
            JOIN (SELECT topic, COUNT(*) AS n, MAX(trial) AS last FROM ear_attempts GROUP BY topic) totals
            ON e.topic=totals.topic AND e.trial=totals.last
        """).fetchall()
        counts = {topic: count for topic, count, _ in rows}
        missed = {topic for topic, _, wrong in rows if wrong}
    remaining = list(CHOICES)
    selected: list[Item] = []
    lessons: set[str] = set()

    def rank(topic: str) -> tuple[int, date, bool, int, int]:
        return (0 if topic in due else 1 if topic in missed else 2,
                due.get(topic, date.max), TOPICS[topic].lesson in lessons,
                counts.get(topic, 0), TOPICS[topic].seed)

    for _ in range(min(5, len(remaining))):
        topic = min(remaining, key=rank)
        if topic in due:
            reason = f"Đến hạn {due[topic]:%d/%m/%Y}"
        elif topic in missed:
            reason = "Lượt gần nhất trả lời sai"
        elif topic in counts:
            reason = f"Đã làm {counts[topic]} câu"
        else:
            reason = "Chưa thử"
        selected.append(Item(topic, reason))
        lessons.add(TOPICS[topic].lesson)
        remaining.remove(topic)
    return tuple(selected)


@dataclass(frozen=True)
class Confusion:
    level: int
    selected: int
    correct: int
    count: int
    opportunities: int
    latest: int


def confusions(history: dict[int, tuple[int, int, int]]) -> list[Confusion]:
    """Count directional errors at one difficulty in the latest 20 attempts."""
    from collections import Counter
    recent = sorted(history.items())[-20:]
    opportunities = Counter((level, correct) for _, (level, _, correct) in recent)
    errors = Counter(row for _, row in recent if row[1] != row[2])
    last = {row: i for i, row in recent}
    ordered = sorted(errors, key=lambda row: (errors[row], last[row]), reverse=True)
    return [Confusion(level, selected, correct, errors[(level, selected, correct)],
                      opportunities[level, correct], last[level, selected, correct])
            for level, selected, correct in ordered]
