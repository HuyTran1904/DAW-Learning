"""Select an offline practice exercise using the current plan and curriculum."""
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .curriculum import BY_ID
from .daily_practice import DailyPractice, daily_practice, daily_tasks
from .diagnostic import practice_start
from .first_session import load_session
from .lesson_audio import GUIDES
from .lesson_checks import CHECKS, responses
from .planner import load_plan
from .priorities import Task
from .progress import load_progress
from .version_analysis import priority_skill
from .weekly import logged_minutes


@dataclass(frozen=True)
class Practice:
    goal: str
    skill: str
    requested: str
    minutes: int
    action: str
    verify: str
    reason: str
    ready: bool = False


@dataclass(frozen=True)
class MentorDay:
    target: str
    goal: str
    available: int
    plan: DailyPractice


def mentor_day(path: Path, day: date) -> MentorDay:
    budget, weekly = load_plan(path, day)
    profile = load_session(path)
    target = profile.get("target", "")
    plan = daily_practice(path, day, budget)
    return MentorDay(target if target in BY_ID else "",
                     weekly or profile.get("short", "") or profile.get("long", ""),
                     plan.remaining, plan)


def planned_practice(task: Task, minutes: int, goal: str) -> Practice:
    """Keep the planner's action and evidence, even for a previously completed lesson."""
    skill = BY_ID[task.skill]
    check = CHECKS[task.skill]
    if task.credited:
        action = f"Tiếp tục từ phút {task.credited+1} trong {minutes} phút. {skill.assignment}"
        verify = skill.assessment
    elif minutes < check.minutes:
        action = f"Trong {minutes} phút, nghe mẫu A/B và ghi lại một thay đổi. Bài đầy đủ dự kiến {check.minutes} phút."
        verify = "Nghe lại A từ đầu và B từ 2,25 giây, rồi đối chiếu lựa chọn với lời giải."
    else:
        action = task.action
        verify = skill.assessment
    return Practice(goal, task.skill, task.skill, minutes, action, verify, task.reason)


def practice_for(path: Path, day: date, skill: str) -> Practice:
    budget, weekly_goal = load_plan(path, day)
    profile = load_session(path)
    goal = weekly_goal or profile.get("short", "") or profile.get("long", "")
    start = practice_start(skill, load_progress(path))
    lesson = BY_ID[start]
    check = CHECKS[start]
    logged = logged_minutes(path, day) or 0
    minutes = min(check.minutes, max(0, budget.production-logged))
    saved = responses(path).get(start)
    task = next((t for t in daily_tasks(path, day) if t.skill == start), None)
    if task and task.credited:
        if not task.remaining:
            return Practice(goal, start, skill, 0, task.action, lesson.assessment, task.reason, ready=True)
        if minutes:
            resumed = planned_practice(task, min(minutes, task.remaining), goal)
            return Practice(goal, start, skill, resumed.minutes, resumed.action, resumed.verify, resumed.reason)
    if not minutes:
        reason = (f"Đã ghi {logged} phút trên quỹ Production {budget.production} phút."
                  if logged else "Quỹ Production hôm nay là 0 phút.")
        action = "Chọn một ngày còn thời gian trong Lịch học ngày để thử bài này."
    elif saved is not None and saved != check.answer:
        reason = "Câu trả lời đã lưu gần nhất của bài này cần ôn."
        action = GUIDES[check.demo] + " Làm lại câu hỏi trong bài."
    elif minutes < check.minutes:
        reason = f"Bài đầy đủ dự kiến {check.minutes} phút. Buổi này tập trung vào mẫu A/B."
        action = GUIDES[check.demo]
    else:
        reason = "Quỹ Production đủ cho thời lượng dự kiến của bài."
        action = lesson.assignment
    verify = lesson.assessment
    if minutes and (minutes < check.minutes or (saved is not None and saved != check.answer)):
        verify = "Nghe lại A từ đầu và B từ 2,25 giây, mô tả thay đổi rồi đối chiếu lời giải trong Cây kỹ năng."
    return Practice(goal, start, skill, minutes, action, verify, reason)


def source_skill(source: dict[str, str]) -> str:
    specific = {"fl-eq": "eq", "fl-balance": "gain_staging", "fl-mixer": "routing",
                "fl-export": "signal_flow", "fl-sampler": "sound_design", "fl-automation": "routing",
                "pop-doubles": "vocal_edit", "rb-earned": "space"}
    domains = {"arrangement": "arrangement", "pocket": "groove", "lowend": "level_balance",
               "vocal": "vocal_comp", "voicing": "voice_leading", "mastering": "mastering", "mixing": "bus_mix",
               "selection": "sound_design", "design": "sound_design"}
    return specific.get(source["id"]) or domains[source["skill"]]


def saved_skill(metrics: dict[str, float | int | None]) -> str | None:
    """Select a follow-up only when the stored snapshot supports the claim."""
    peak = "Sample peak (dBFS)"
    hits = metrics.get("Rail hits (samples)")
    priority = priority_skill(metrics)
    if priority:
        return priority
    if metrics.get(peak) is not None and hits == 0:
        return "level_balance"
    return None
