"""Versioned classroom storage. No UI or HTTP dependencies."""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from coach.curriculum import SKILLS
from coach.history import database
from coach.daily_practice import daily_tasks
from coach.first_session import load_session
from coach.lesson_checks import CHECKS, due_quizzes
from coach.assessments import review_summary
from coach.learning_path import learning_path
from coach.progress import load_progress
from coach.weekly import LOCAL_ZONE, logged_minutes, week
from . import rewards


class Conflict(Exception):
    pass


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Note(Model):
    pitch: int = Field(ge=0, le=127)
    tick: int = Field(ge=0)
    length: int = Field(gt=0)
    velocity: int = Field(ge=1, le=127)
    track: Literal["Kick", "Clap"]


class Score(Model):
    notes: list[Note] = Field(max_length=128)
    bpm: int = Field(ge=40, le=240)
    ppq: int = Field(ge=24, le=32767)
    beats: Literal[4]
    unit: Literal[4]

    @model_validator(mode="after")
    def within_bar(self) -> "Score":
        if any(n.tick+n.length > self.ppq*self.beats for n in self.notes):
            raise ValueError("outside bar")
        return self


class Draft(Model):
    revision: int = Field(ge=0, le=2**53-1)
    score: Score
    step: int = Field(ge=0, le=4)


class Submission(BaseModel):
    model_config = ConfigDict(extra="forbid")
    attempt_id: UUID
    draft: Draft
    lesson: Literal["midi_edit"]
    exercise: Literal["clap"]
    content: Literal[1]


class Result(Model):
    xp: int = 0
    practiced: bool = False
    message: str
    passed: bool
    score: Score
    revision: int
    saved: str
    attempt_id: str


class Lesson(Model):
    id: str
    title: str
    objective: str
    prerequisites: list[str]
    steps: int
    minutes: int
    due: bool
    confirmed: bool
    reason: str


class Library(Model):
    resume: str
    suggested: list[str]
    rewards: rewards.Summary
    target: Score
    draft: Draft
    lessons: list[Lesson]
    results: list[Result]
    path: list[str]
    goal: str
    today: int | None
    minutes: int


def example(late: bool = False) -> Score:
    return Score(ppq=2400, bpm=100, beats=4, unit=4, notes=[
        Note(tick=i*2400+(600 if late and i == 3 else 0), pitch=39 if i%2 else 36,
             length=480, velocity=100, track="Clap" if i%2 else "Kick")
        for i in range(4)])


def feedback(score: Score) -> tuple[bool, str]:
    for track, pitch, offsets in (("Kick", 36, (0, 2)), ("Clap", 39, (1, 3))):
        notes = sorted((n for n in score.notes if n.track == track), key=lambda n: n.tick)
        if len(notes) != len(offsets):
            issue = "thiếu" if len(notes) < len(offsets) else "thừa"
            return False, f"{track} có {len(notes)} nốt, {issue} so với 2 nốt mẫu. Đối chiếu từng phách."
        for index, (note, beat) in enumerate(zip(notes, offsets)):
            label = track + (" thứ hai" if index else " đầu")
            if note.pitch != pitch:
                return False, f"{label} ở MIDI {note.pitch}. Chọn MIDI {pitch}."
            delta = (note.tick - beat*score.ppq)*60000/(score.ppq*score.bpm)
            if abs(delta) > 10:
                timing, direction = ("trễ", "trái") if delta > 0 else ("sớm", "phải")
                return False, (f"{label} vào {timing} {abs(delta):.2f}".rstrip("0").rstrip(".")
                               + f" ms. Dịch sang {direction} tới bước {beat*4+1} ở {score.bpm} BPM.")
    return True, "Cả bốn nốt đúng cao độ và trong ±10 ms. Thử đếm phách khi tắt mẫu."


def migrate(path: Path) -> None:
    with database(path) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS classroom_meta(version INTEGER PRIMARY KEY, goal TEXT NOT NULL)")
        db.execute("INSERT OR IGNORE INTO classroom_meta VALUES(1,'')")
        db.execute("CREATE TABLE IF NOT EXISTS classroom_drafts(exercise TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("""CREATE TABLE IF NOT EXISTS classroom_attempts(
            id TEXT PRIMARY KEY, payload TEXT NOT NULL, result TEXT NOT NULL)""")
        rewards.schema(db)
        db.execute("CREATE TABLE IF NOT EXISTS classroom_edits(exercise TEXT PRIMARY KEY)")


def current(db: sqlite3.Connection) -> Draft:
    row = db.execute("SELECT payload FROM classroom_drafts WHERE exercise='clap'").fetchone()
    return Draft.model_validate_json(row[0]) if row else Draft(revision=0, step=0, score=example(True))


def write(db: sqlite3.Connection, draft: Draft) -> Draft:
    updated = draft.model_copy(update={"revision": draft.revision+1})
    db.execute("INSERT OR REPLACE INTO classroom_drafts VALUES('clap',?)", (updated.model_dump_json(),))
    return updated


def library(path: Path) -> Library:
    progress = load_progress(path)
    today = datetime.now(LOCAL_ZONE).date()
    due = due_quizzes(path, today)
    evidence = review_summary(path)
    tasks = daily_tasks(path,today)
    reasons = {task.skill:task.reason for task in tasks}
    resume = next((key for key,value in progress.items() if value.steps<3),"")
    lessons = [Lesson(id=s.id, title=s.title, objective=s.objective, prerequisites=list(s.prerequisites),
                      minutes=CHECKS[s.id].minutes, due=s.id in due, reason=reasons.get(s.id, ""),
                      confirmed=evidence.get(s.id, (0,0,False))[2],
                      steps=progress[s.id].steps if s.id in progress else 0) for s in SKILLS]
    goal = load_session(path).get("target", "")
    with database(path) as db:
        db.execute("BEGIN")
        draft = current(db)
        totals = rewards.summary(db,today)
        results = [Result.model_validate_json(row[0]) for row in db.execute(
            "SELECT result FROM classroom_attempts ORDER BY rowid DESC LIMIT 50")]
    return Library(resume=resume,suggested=list(dict.fromkeys(t.skill for t in tasks))[:3],
                   rewards=totals,target=example(), draft=draft, lessons=lessons, results=results, goal=goal,
                   path=list(learning_path(goal)), today=logged_minutes(path, today),
                   minutes=sum(day.actual or 0 for day in week(path, today)))


def save(path: Path, draft: Draft) -> Draft:
    with database(path) as db:
        db.execute("BEGIN IMMEDIATE")
        old = current(db)
        if old.revision != draft.revision:
            if old == draft.model_copy(update={"revision": draft.revision+1}):
                return old
            raise Conflict
        reference = example()
        if draft.step == 4 or len(draft.score.notes) != 4 or draft.score.notes[:3] != reference.notes[:3]:
            raise ValueError
        last = draft.score.notes[-1]
        if (draft.score.ppq != 2400 or draft.score.bpm != 100 or last.tick % 600
                or last.model_copy(update={"tick":7200}) != reference.notes[-1]):
            raise ValueError
        if draft.score != old.score:
            db.execute("INSERT OR IGNORE INTO classroom_edits VALUES('clap')")
        return write(db, draft)


def submit(path: Path, item: Submission, *, now: datetime | None = None) -> Result:
    key = str(item.attempt_id)
    when = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    with database(path) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT payload,result FROM classroom_attempts WHERE id=?", (key,)).fetchone()
        if row:
            if row[0] != item.model_dump_json():
                raise Conflict
            return Result.model_validate_json(row[1])
        if item.draft != current(db) or item.draft.step == 4:
            raise Conflict
        passed, message = feedback(item.draft.score)
        saved = write(db, item.draft.model_copy(update={"step":4}))
        result = Result(message=message, passed=passed, score=saved.score, revision=saved.revision,
                        attempt_id=key, saved=when.isoformat())
        db.execute("INSERT INTO classroom_attempts VALUES(?,?,?)",
                   (key, item.model_dump_json(), result.model_dump_json()))
        edited = db.execute("DELETE FROM classroom_edits WHERE exercise='clap'").rowcount
        if edited and saved.score != example(True):
            result.practiced = True
            result.xp = rewards.grant(db,key,f"{item.exercise}/{item.content}",
                                      when.astimezone(LOCAL_ZONE).date(),passed)
            db.execute("UPDATE classroom_attempts SET result=? WHERE id=?", (result.model_dump_json(),key))
        return result
