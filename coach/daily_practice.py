"""Allocate curriculum and due listening practice from the same production budget."""
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path

from .course import deadlines, mappings
from .assessments import practice_evidence
from .ear_training import due_reviews
from .ear_round import Item, plan as listening_plan
from .first_session import load_session
from .history import latest_project_metrics
from .lesson_checks import CHECKS, due_quizzes, needs_review
from .planner import Budget, practice_blocks
from .priorities import Task, prioritize
from .progress import load_progress
from .weekly import logged_minutes, recent_minutes
from .weekly_goals import Targets, load as load_targets, review


@dataclass(frozen=True)
class DailyPractice:
    lessons: list[tuple[Task, int]]
    reviews: list[tuple[date, str]]
    review_minutes: int
    free: int
    logged: int | None = None
    listening: Item | None = None
    quiz_goal: bool = False
    export_goal: bool = False
    ready: tuple[Task, ...] = ()

    @property
    def remaining(self) -> int:
        return self.free + self.review_minutes + sum(minutes for _, minutes in self.lessons)


def allocate(budget: Budget, tasks: list[Task], reviews: list[tuple[date, str]]) -> DailyPractice:
    budget.validate()
    available = budget.production
    # Keep a short session focused on its highest-priority lesson.
    lesson_reserve = min(10, tasks[0].remaining or 10) if tasks else 0
    review_minutes = 0
    if reviews and available > lesson_reserve:
        review_minutes = min(5, available - lesson_reserve)
    remaining = available - review_minutes
    slots = 2 if review_minutes else 3
    lessons = practice_blocks(Budget(remaining, 0, 0, 0), tasks[:slots])
    return DailyPractice(lessons, sorted(reviews), review_minutes,
                         remaining - sum(minutes for _, minutes in lessons))


def daily_tasks(path: Path, day: date) -> list[Task]:
    """Only regular lessons consume previously attributed study minutes."""
    tasks = prioritize(load_progress(path), latest_project_metrics(path), deadlines(mappings(path)),
                       study_day=day, quiz_review=needs_review(path), scheduled=due_quizzes(path, day),
                       target=load_session(path).get("target", ""), practice=practice_evidence(path), limit=None)
    return apply_credit(tasks, recent_minutes(path, day), day)


def apply_credit(tasks: list[Task], recent: dict[str, int], day: date) -> list[Task]:
    result = []
    for task in tasks:
        if not task.lesson:
            result.append(task)
            continue
        duration = CHECKS[task.skill].minutes
        credited = min(recent.get(task.skill, 0), duration)
        reason = task.reason
        if credited:
            reason += (f" Trong 7 ngày đến {day:%d/%m}, đã tính {credited}/{duration} phút theo bài. "
                       "Đối chiếu sản phẩm với yêu cầu trước khi đánh dấu tiến độ.")
        action = task.action
        if credited == duration:
            action = "Đã đủ thời lượng dự kiến. Kiểm tra lại sản phẩm và ghi minh chứng trong bài."
        elif credited:
            action = f"Còn {duration-credited} phút theo dự kiến. {task.action}"
        result.append(replace(task, credited=credited, remaining=duration-credited, reason=reason, action=action))
    return result


def daily_practice(path: Path, day: date, budget: Budget) -> DailyPractice:
    budget.validate()
    ranked = daily_tasks(path, day)
    ready = tuple(t for t in ranked if t.remaining == 0)
    tasks = [t for t in ranked if t.remaining != 0]
    logged = logged_minutes(path, day)
    remaining = max(0, budget.production-(logged or 0))
    reviews = due_reviews(path, day)
    ear = quiz = export = False
    if remaining and load_targets(path, day) != Targets():
        row = review(path, day, day)
        current = row.days[day.weekday()]
        ear = not current.ear and sum(d.ear for d in row.days) < row.target.ear
        quiz = not current.quiz and sum(d.quiz for d in row.days) < row.target.quiz
        export = not current.exported and sum(d.exported for d in row.days) < row.target.exports
    # An optional ear exercise must not be reported as a due repetition.
    if ear and remaining >= 5:
        listening = None if reviews else listening_plan(path, day)[0]
        plan = allocate(Budget(remaining-5, 0, 0, 0), tasks[:2], [])
        return replace(plan, logged=logged, reviews=sorted(reviews), review_minutes=5,
                       listening=listening, quiz_goal=quiz, export_goal=export, ready=ready)
    plan = allocate(Budget(remaining, 0, 0, 0), tasks, reviews)
    return replace(plan, logged=logged, quiz_goal=quiz, export_goal=export, ready=ready)
