"""Local performance exercises using the same pitch and onset detectors as Analyzer."""
import csv
from dataclasses import dataclass
from io import BytesIO, StringIO
from pathlib import Path

import numpy as np
import soundfile as sf

from .audio import analyze
from .ear_training import SCHEMA
from .history import database
from .musical_analysis import onset_times, pitch_contour

PITCH = "Hát theo nốt mẫu"
TAPS = "Gõ lại tiết tấu"
LESSONS = {PITCH: "keys", TAPS: "pulse"}


@dataclass(frozen=True)
class Exercise:
    topic: str
    index: int
    level: int
    target: tuple[float, ...]
    tolerance: int

    def wav(self) -> bytes:
        rate = 16000
        t = np.arange(3*rate)/rate
        if self.topic == PITCH:
            audio = .22*np.sin(2*np.pi*self.target[0]*t)*np.minimum(1, np.minimum(t, 3-t)*50)
        else:
            audio = np.zeros_like(t)
            for start in self.target:
                phase = np.clip((t-start)/.05, 0, 1)
                audio += .5*np.sin(2*np.pi*900*t)*np.sin(np.pi*phase)**2
        buf = BytesIO()
        sf.write(buf, audio, rate, format="WAV", subtype="PCM_16")
        return buf.getvalue()


def exercise(topic: str, index: int, level: int) -> Exercise:
    if topic not in LESSONS or level not in range(3) or index < 0:
        raise ValueError("Bài thực hành không hợp lệ.")
    if topic == PITCH:
        note = (57, 60, 62, 55, 59, 64, 53)[index % 7]
        return Exercise(topic, index, level, (440*2**((note-69)/12),), (50, 35, 20)[level])
    grids = (((0, 2, 4, 6), (0, 2, 4, 8), (0, 2, 6, 8)),
             ((0, 2, 3, 6, 8), (0, 1, 4, 6, 8), (0, 2, 4, 5, 8)),
             ((0, 1, 3, 4, 7, 8), (0, 2, 3, 5, 6, 8), (0, 1, 4, 5, 7, 8)))
    return Exercise(topic, index, level, tuple(.2 + .25*i for i in grids[level][index % 3]),
                    (100, 75, 50)[level])


@dataclass(frozen=True)
class Point:
    time_s: float
    measured: float
    target: float | None
    error: float | None


@dataclass(frozen=True)
class Result:
    passed: bool
    evidence: str
    points: tuple[Point, ...] = ()


def assess(task: Exercise, data: bytes) -> Result:
    report = analyze(data)
    if len(report.samples) > 12*report.rate:
        raise ValueError("Cắt bản thu còn tối đa 12 giây và thử lại.")
    if task.topic == PITCH:
        rows = pitch_contour(report)
        if len(rows) < 20:
            raise ValueError("Chưa đủ 20 khung cao độ. Ngân riêng một nốt ít nhất một giây rồi thu lại.")
        cents = 1200*np.log2(np.array([r["f0_hz"] for r in rows])/task.target[0])
        fraction = np.mean(abs(cents) <= task.tolerance)
        points = tuple(Point(float(r["time_s"]), float(r["f0_hz"]), task.target[0], float(delta))
                       for r, delta in zip(rows, cents))
        return Result(bool(fraction >= .75),
                      f"Đích {task.target[0]:.1f} Hz. Trung vị lệch {np.median(cents):+.1f} cent. "
                      f"{np.count_nonzero(abs(cents) <= task.tolerance)}/{len(rows)} khung trong ±{task.tolerance} cent.", points)
    times = onset_times(report)
    if len(times) < 2:
        raise ValueError("Chưa phát hiện đủ hai tiếng gõ. Thu lại với từng tiếng ngắn, rõ và tách nhau.")
    if len(times) != len(task.target):
        return Result(False, f"Phát hiện {len(times)} tiếng gõ, mẫu có {len(task.target)}. Kiểm tra tiếng thừa hoặc thiếu.",
                      tuple(Point(float(t), float(t), None, None) for t in times))
    errors = 1000*((times-times[0]) - (np.array(task.target)-task.target[0]))
    points = tuple(Point(float(t), float(t), float(times[0] + ref - task.target[0]), float(err))
                   for t, ref, err in zip(times, task.target, errors))
    worst = int(np.argmax(abs(errors[1:]))) + 1
    return Result(bool(abs(errors[worst]) <= task.tolerance + 1e-6),
                  f"Đủ {len(times)} tiếng. Sau khi căn tiếng đầu, sai lệch lớn nhất ở tiếng {worst+1} "
                  f"({times[worst]:.2f} s trong bản thu), {errors[worst]:+.0f} ms. Ngưỡng ±{task.tolerance} ms.", points)


DETAILS = """CREATE TABLE IF NOT EXISTS imitation_results (
    topic TEXT, trial INTEGER, evidence TEXT NOT NULL, PRIMARY KEY(topic,trial),
    FOREIGN KEY(topic,trial) REFERENCES ear_attempts(topic,trial) ON DELETE CASCADE)"""


def save_result(path: Path, task: Exercise, result: Result) -> bool:
    with database(path) as conn:
        conn.execute(SCHEMA)
        conn.execute(DETAILS)
        key = (task.topic, task.index)
        if not conn.execute("INSERT OR IGNORE INTO ear_attempts(topic,trial,level,answer,correct) VALUES(?,?,?,?,1)",
                            (*key, task.level, int(result.passed))).rowcount:
            return False
        conn.execute("INSERT INTO imitation_results VALUES(?,?,?)", (*key, result.evidence))
        return True


def evidence(path: Path, topic: str) -> dict[int, str]:
    with database(path) as conn:
        conn.execute(SCHEMA)
        conn.execute(DETAILS)
        return dict(conn.execute("SELECT trial,evidence FROM imitation_results WHERE topic=?", (topic,)))


def trace_csv(task: Exercise, result: Result) -> bytes:
    """Only numeric measurements from this submission, with explicit units."""
    buf = StringIO(newline="")
    writer = csv.writer(buf)
    pitch = task.topic == PITCH
    unit, error_unit = ("hz", "cent") if pitch else ("s", "ms")
    writer.writerow(("index", "time_s", f"measured_{unit}", f"target_{unit}",
                     f"error_{error_unit}", f"tolerance_{error_unit}"))
    for i, point in enumerate(result.points, 1):
        writer.writerow((i, round(point.time_s, 6), round(point.measured, 6),
                         None if point.target is None else round(point.target, 6),
                         None if point.error is None else round(point.error, 4), task.tolerance))
    return buf.getvalue().encode("utf-8-sig")


def comparison_audio(task: Exercise, result: Result, data: bytes) -> tuple[bytes, bytes]:
    """Play the strongest recorded channel against a time-aligned synthetic guide."""
    report = analyze(data)
    if len(report.samples) > 12 * report.rate or not result.points:
        raise ValueError("Cần bản thu tối đa 12 giây đã đo.")
    channel = np.argmax(np.mean(report.samples**2, axis=0))
    take = report.samples[:, channel]
    rate = report.rate
    if task.topic == PITCH:
        t = np.arange(len(take)) / rate
        # Each accepted pitch frame covers 64 ms. Leave unvoiced gaps silent.
        mask = np.zeros(len(take))
        for point in result.points:
            lo = max(0, round((point.time_s - .032) * rate))
            hi = min(len(take), round((point.time_s + .032) * rate))
            if hi > lo:
                fade = np.minimum(1., np.minimum(t[lo:hi]-t[lo], t[hi-1]-t[lo:hi]) / .008)
                mask[lo:hi] = np.maximum(mask[lo:hi], fade)
        guide = np.sin(2*np.pi*task.target[0]*t) * mask
    else:
        starts = [round((result.points[0].time_s + x - task.target[0])*rate) for x in task.target]
        t = np.arange(round(.05*rate)) / rate
        click = np.sin(2*np.pi*900*t) * np.sin(np.pi*t/.05)**2
        length = max(len(take), starts[-1] + len(click))
        take = np.pad(take, (0, length-len(take)))
        guide = np.zeros(length)
        for start in starts:
            guide[start:start+len(click)] += click
    peak = float(np.max(np.abs(take)))
    limit = min(peak, .5)

    def encode(x: np.ndarray) -> bytes:
        buf = BytesIO()
        scaled = x * (limit / max(float(np.max(np.abs(x))), 1e-12))
        sf.write(buf, scaled, rate, format="WAV", subtype="PCM_16")
        return buf.getvalue()

    return encode(take), encode(guide)
