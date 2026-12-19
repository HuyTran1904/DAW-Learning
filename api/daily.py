"""Local, level-matched EQ listening trials."""
from datetime import datetime
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from secrets import choice
from typing import Literal
from uuid import UUID

import numpy as np
from scipy.signal import lfilter
import soundfile as sf

from coach.first_session import starter_audio
from coach.history import database
from coach.weekly import LOCAL_ZONE
from .classroom import Model, Conflict


class DailyAnswer(Model):
    guess: Literal["A", "B", "study"]


class DailyTrial(Model):
    answer: str
    guess: str
    total: int
    correct: int
    today: int
    clap: bool
    spectrum: list[float]


@lru_cache(maxsize=1)
def pair() -> tuple[bytes, bytes, list[float]]:
    x, rate = sf.read(BytesIO(starter_audio(False)))
    # Peaking biquad, 2.5 kHz, Q 1, -6 dB.
    w = 2 * np.pi * 2500 / rate
    alpha, gain, c = np.sin(w) / 2, 10 ** (-6 / 40), -2 * np.cos(w)
    y = lfilter([1+alpha*gain, c, 1-alpha*gain], [1+alpha/gain, c, 1-alpha/gain], x)
    y *= np.linalg.norm(x) / np.linalg.norm(y)
    peak = max(np.max(abs(x)), np.max(abs(y)), 1.)
    def encode(signal: np.ndarray) -> bytes:
        stream = BytesIO()
        sf.write(stream, signal / peak, rate, format="WAV")
        return stream.getvalue()
    edges = np.geomspace(20, min(rate/2, 20000), 97)
    fft = np.abs(np.fft.rfft(x / peak)) * 2 / len(x)
    bins = np.rint(edges * len(x) / rate).astype(int)
    spectrum = [float(20*np.log10(max(1e-6, fft[a:b].max()))) for a,b in zip(bins,bins[1:])]
    return encode(x), encode(y), spectrum


def local_day() -> str:
    return datetime.now(LOCAL_ZONE).date().isoformat()


def trial(path: Path, key: UUID, item: DailyAnswer | None = None) -> DailyTrial:
    with database(path) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS daily_eq_v1(
            id TEXT PRIMARY KEY, x TEXT NOT NULL, guess TEXT DEFAULT '', day TEXT DEFAULT '')""")
        uid = str(key)
        db.execute("INSERT OR IGNORE INTO daily_eq_v1(id,x) VALUES (?,?)", (uid,choice("AB")))
        x, guess = db.execute("SELECT x,guess FROM daily_eq_v1 WHERE id=?", (uid,)).fetchone()
        today = local_day()
        if item:
            if guess and item.guess != guess:
                raise Conflict
            if not guess:
                guess = item.guess
                db.execute("UPDATE daily_eq_v1 SET guess=?,day=? WHERE id=?", (guess,today,uid))
        clap = bool(db.execute("""SELECT 1 FROM classroom_practice
            WHERE day=? AND exercise='clap' AND passed=1 LIMIT 1""",(today,)).fetchone()) if db.execute(
            "SELECT 1 FROM sqlite_master WHERE name='classroom_practice'").fetchone() else False
        total, correct, count = db.execute("""SELECT count(*), count(*) FILTER(WHERE x=guess),
            count(*) FILTER(WHERE day=?) FROM daily_eq_v1 WHERE guess IN ('A','B')""",(today,)).fetchone()
    return DailyTrial(answer=x if guess else "", guess=guess, total=total, correct=correct,
                 today=count, clap=clap, spectrum=pair()[2])


def wave(path: Path, key: UUID, source: str) -> bytes:
    if source == "X":
        with database(path) as db:
            row = db.execute("SELECT x FROM daily_eq_v1 WHERE id=?", (str(key),)).fetchone()
            if not row:
                raise ValueError
            source = row[0]
    if source not in ("A","B"):
        raise ValueError
    return pair()[int(source == "B")]
