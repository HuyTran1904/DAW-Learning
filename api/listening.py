"""Generate matched previews in memory and persist audio-free V1 ABX sessions."""
from base64 import b64encode
from pathlib import Path
from typing import Literal
from uuid import UUID

from pydantic import Field
from coach import abx_history as history
from coach.audio import analyze,MAX_UPLOAD_BYTES
from coach.reference import matching_gains,preview
from .classroom import Model


class Cue(Model):
    start_a: float
    start_b: float
    duration: float
    gain_a: float
    gain_b: float
    matched: bool


class Pair(Model):
    a: str
    b: str
    cue: Cue


class Trial(Model):
    token: str
    cue: Cue
    actual: list[Literal["A","B"]] = Field(min_length=8,max_length=8)
    choices: list[Literal["A","B"]] = Field(min_length=8,max_length=8)
    metric: Literal["rms","crest","bass","side"]


class Log(Model):
    token: str
    origin: str
    saved: str
    score: int
    csv: str


def prepare(data: bytes, split: int, a: float, b: float, length: float, match: bool) -> Pair:
    if not (.5<=length<=8 and 0<split<=MAX_UPLOAD_BYTES and 0<len(data)-split<=MAX_UPLOAD_BYTES):
        raise ValueError
    left=analyze(data[:split],start=a,duration=length)
    right=analyze(data[split:],start=b,duration=length)
    gains=matching_gains(left,right) if match else None
    ga,gb=gains or (0.,0.)
    return Pair(a=b64encode(preview(left,ga)).decode("ascii"),b=b64encode(preview(right,gb)).decode("ascii"),
                cue=Cue(start_a=a,start_b=b,duration=length,gain_a=ga,gain_b=gb,matched=gains is not None))


def record(path: Path,trial: Trial) -> int:
    c=trial.cue
    session=history.Session(UUID(trial.token).hex,trial.metric,str(int(c.matched)),
                            (c.start_a,c.start_b,c.duration,c.gain_a,c.gain_b),
                            tuple(zip(trial.actual,trial.choices)))
    history.save(path,session.export().encode(),"player")
    return session.score


def entries(path: Path) -> list[Log]:
    return [Log(token=e.session.token,origin=e.origin,saved=e.saved.isoformat(),
                score=e.session.score,csv=e.session.export()) for e in history.history(path)]
