"""Build held-out synthetic evaluation cases without storing audio samples."""
import argparse
from io import BytesIO
from pathlib import Path
import sqlite3

import numpy as np
import soundfile as sf

from .audio import analyze
from .grade_cases import digest, line, make_case, partition, validate
from .grading import Exercise, grade
from .grading_library import index
from .history import snapshot

RATE = 16000


def wav(signal: np.ndarray) -> bytes:
    buffer = BytesIO()
    sf.write(buffer, np.column_stack([signal,signal]), RATE, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


def example(skill: str) -> tuple[Exercise, bytes, bytes, dict[str,bytes]]:
    t = np.arange(2*RATE)/RATE
    tone = np.sin(2*np.pi*220*t)
    if skill == "arrangement":
        task = Exercise(skill,["Pop ballad"],"Nhận ra chorus","Arrangement",sections=(0.,1.,1.,2.))
        return task,wav(tone*np.where(t<1,.1,.2)),wav(tone*np.where(t<1,.07,.2)),{}
    if skill == "pocket":
        task = Exercise(skill,["Pop R&B"],"Giữ cảm giác sau nhịp","Demo",bpm=120,origin=0.,aligned=True)
        pulse = .22*tone*((t-.03)%.5 < .05)
        backing = .03*np.sin(2*np.pi*330*t)
        return task,wav(pulse+backing),wav(.22*tone*((t-.01)%.5<.05)+backing),{"pulse":wav(pulse)}
    task = Exercise(skill,["Melodic trap"],"Nghe attack kick trên đuôi 808","Mix",aligned=True)
    kick = .2*np.sin(2*np.pi*48*t)*((t>=.5)&(t<1))
    bass = .15*np.sin(2*np.pi*53*t)
    return task,wav(kick+bass),wav(kick+.8*bass),{"kick":wav(kick),"808":wav(bass)}


def examples(conn: sqlite3.Connection) -> list[dict]:
    index(conn)
    cases = []
    for skill in ("arrangement","pocket","lowend"):
        task, a, b, stems = example(skill)
        task.stems = {role: analyze(data) for role,data in stems.items()}
        work = next(name for i in range(1000) if partition(name := f"fixture-v1-{skill}-{i}") == "test")
        mix = analyze(a)
        assets = {"mix":digest(a),**{role:digest(data) for role,data in stems.items()}}
        revision = dict(sha256=digest(b),measurements=snapshot(analyze(b)),aligned=True)
        for take in ("context","mix-only"):
            if take == "mix-only":
                task.stems = {}
                task.sections = ()
                task.origin = None
                task.aligned = False
                assets = {"mix": digest(a)}
            result = grade(conn,mix,task)
            cases.append(make_case(work,work,take,task,result,assets,revision,"","synthetic"))
    # A known negative: same bass band, but the two tracks play at different times.
    t = np.arange(2*RATE)/RATE
    kick = .12*np.sin(2*np.pi*51*t)*(t<.75)
    bass = .18*np.sin(2*np.pi*55*t)*(t>=1)
    stems = {"kick":wav(kick),"808":wav(bass)}
    a = wav(kick+bass)
    task = Exercise("lowend",["Melodic trap"],"Giữ khoảng trống giữa các bè","Mix",aligned=True,
                    stems={k:analyze(v) for k,v in stems.items()})
    work = next(name for i in range(1000) if partition(name := f"fixture-v1-separated-{i}") == "test")
    assets = {"mix":digest(a),**{k:digest(v) for k,v in stems.items()}}
    cases.append(make_case(work,work,"separated",task,grade(conn,analyze(a),task),assets,None,"","synthetic"))
    validate(cases)
    return cases


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    args = parser.parse_args()
    conn = sqlite3.connect(":memory:")
    try:
        cases = examples(conn)
        with args.out.open("x",encoding="utf-8") as file:
            file.writelines(line(case)+"\n" for case in cases)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
