"""Adapt existing curriculum and review evidence without changing grading."""
from dataclasses import asdict
from pathlib import Path
from pydantic import Field

from coach.curriculum import BY_ID
from coach.lesson_audio import GUIDES, lesson_demo
from coach.lesson_checks import CHECKS, LESSON_GUIDES, review_schedule, save_response
from coach.progress import LessonProgress, load_progress, save_progress
from .classroom import Model


class Notes(Model):
    studied: bool
    practiced: bool
    reviewed: bool
    resources: str = Field(max_length=4000)
    evidence: str = Field(max_length=4000)
    updated: str


class Detail(Model):
    notes: Notes
    theory: str
    example: str
    mistake: str
    task: str
    criteria: str
    listen: str
    question: str
    options: list[str]
    review: str | None


class Response(Model):
    choice: str


class Explanation(Model):
    correct: bool
    explanation: str
    review: str


def notes(path: Path, skill: str) -> Notes:
    return Notes(**asdict(load_progress(path).get(skill, LessonProgress())))


def save(path: Path, skill: str, value: Notes) -> Notes:
    save_progress(path, skill, LessonProgress(**value.model_dump()), expected=value.updated)
    return notes(path, skill)


def read(path: Path, skill: str) -> Detail:
    lesson = BY_ID[skill]
    guide = LESSON_GUIDES[skill]
    check = CHECKS[skill]
    due = review_schedule(path).get(skill)
    return Detail(notes=notes(path,skill),theory=guide.theory,example=guide.example,
                  mistake=guide.mistake,task=lesson.assignment,criteria=lesson.assessment,
                  listen=GUIDES[check.demo],question=check.question,
                  options=sorted([check.alternative,check.answer]),
                  review=due.due.isoformat() if due else None)


def answer(path: Path, skill: str, response: Response) -> Explanation:
    check=CHECKS[skill]
    save_response(path,skill,response.choice)
    return Explanation(correct=response.choice==check.answer,explanation=check.explanation,
                       review=review_schedule(path)[skill].due.isoformat())


def audio(skill: str) -> bytes:
    return lesson_demo(CHECKS[skill].demo)
