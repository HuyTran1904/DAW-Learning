"""Reuse V1 listening, diagnostic and stem checks."""
from datetime import datetime
from dataclasses import asdict
from pathlib import Path

from coach import ear_training as ear,ear_round,diagnostic,stems
from coach.audio import analyze,MAX_AUDIO_BYTES
from coach.progress import load_progress
from coach.lesson_checks import CHECKS,responses
from coach.listening_prompt import listening_prompt
from coach.weekly import LOCAL_ZONE
from .classroom import Model,Conflict


class Answer(Model):
    topic: str
    index: int
    choice: str


class Past(Model):
    index: int
    level: int
    selected: str
    correct: str


class Question(Model):
    topic: str
    topics: list[str]
    skill: str
    index: int
    level: int
    prompt: str
    options: list[str]
    past: list[Past]
    explanation: str
    suggested: list[str]


def question(path: Path,topic: str,index: int | None=None) -> Question:
    if topic not in ear.TOPICS:
        raise ValueError
    previous=ear.attempt_history(path,topic)
    q=ear_round.next_question(path,topic)
    if index is None or index==q.index:
        index=q.index
        level=q.level
        explanation=""
    elif index in previous:
        level=previous[index][0]
        explanation=ear.make_trial(topic,index,level).explanation
    else:
        raise ValueError
    history=[Past(index=i,level=lv,selected=ear.CHOICES[topic][a],correct=ear.CHOICES[topic][c])
             for i,(lv,a,c) in previous.items()]
    return Question(topic=topic,topics=list(ear.TOPICS),skill=ear.TOPICS[topic].lesson,index=index,
                    level=level,prompt=listening_prompt(topic,level),options=list(ear.trial_choices(topic,level)),
                    past=history,explanation=explanation,
                    suggested=[item.topic for item in ear_round.plan(path,datetime.now(LOCAL_ZONE).date())])


def sound(path: Path,topic: str,index: int) -> bytes:
    q=question(path,topic,index)
    return ear.make_trial(q.topic,q.index,q.level).audio


def record(path: Path,item: Answer) -> Question:
    q=question(path,item.topic,item.index)
    if item.choice not in q.options:
        raise ValueError
    trial=ear.make_trial(q.topic,q.index,q.level)
    selected=ear.CHOICES[q.topic].index(item.choice)
    if not ear.record(path,q.topic,q.index,q.level,selected,trial.correct):
        if ear.attempt_history(path,q.topic)[q.index][1]!=selected:
            raise Conflict
    return question(path,item.topic,item.index)


class Domain(Model):
    id: str
    title: str
    start: str
    question: str
    options: list[str]
    selected: str
    explanation: str
    correct: bool


def survey(path: Path) -> list[Domain]:
    saved=responses(path)
    progress=load_progress(path)
    return [Domain(id=skill,title=title,start=diagnostic.practice_start(skill,progress),
                   question=CHECKS[skill].question,options=sorted([CHECKS[skill].answer,CHECKS[skill].alternative]),
                   selected=saved.get(skill,""),correct=saved.get(skill)==CHECKS[skill].answer,
                   explanation=CHECKS[skill].explanation if skill in saved else "")
            for skill,title in diagnostic.DOMAINS.items()]


class Track(Model):
    name: str
    duration: float
    rms: float | None
    peak: float | None
    lufs: float | None


class Overlap(Model):
    first: str
    second: str
    band: str
    first_share: float
    second_share: float


class Window(Model):
    first: str
    second: str
    band: str
    start: float
    end: float
    share: float


class Comparison(Model):
    stems: list[Track]
    overlaps: list[Overlap]
    windows: list[Window]


def compare(data: bytes,sizes: str) -> Comparison:
    parts=[int(s) for s in sizes.split(",")]
    if not 2<=len(parts)<=9 or sum(parts)!=len(data) or not all(0<s<=MAX_AUDIO_BYTES for s in parts):
        raise ValueError
    tracks=[]
    offset=0
    for i,size in enumerate(parts,1):
        tracks.append(stems.summarize(f"Stem {i}",analyze(data[offset:offset+size])))
        offset+=size
    return Comparison(stems=[Track(name=s.name,duration=s.duration,rms=s.rms_dbfs,peak=s.peak_dbfs,lufs=s.lufs)
                             for s in tracks],
                      overlaps=[Overlap(**asdict(o)) for o in stems.listening_checks(tracks)],
                      windows=[Window(**asdict(w)) for w in stems.timed_checks(tracks)])
