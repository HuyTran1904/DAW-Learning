"""Conservative monophonic pitch and transient estimates for practice material."""
from collections.abc import Iterable, Iterator
from math import gcd
import csv
from dataclasses import dataclass
from io import StringIO
import numpy as np

from .audio import Report


def _reference_notes(reference: str) -> Iterator[tuple[float, float, int]]:
    reader = csv.reader(StringIO(reference.strip().lstrip("\ufeff")), strict=True)
    previous_end = 0.0
    try:
        if next(reader, None) != ["start_s", "end_s", "midi"]:
            raise ValueError("Dòng 1: cần ba cột start_s,end_s,midi.")
        for fields in reader:
            if not fields:
                continue
            line = reader.line_num
            if len(fields) != 3:
                raise ValueError(f"Dòng {line}: cần đúng ba giá trị start_s,end_s,midi.")
            try:
                start, end = float(fields[0]), float(fields[1])
                midi = int(fields[2])
            except ValueError as exc:
                raise ValueError(f"Dòng {line}: nhập thời điểm bằng số và MIDI bằng số nguyên.") from exc
            if not np.isfinite([start, end]).all() or not previous_end <= start < end:
                raise ValueError(f"Dòng {line}: kiểm tra thời gian bắt đầu, kết thúc và các nốt chồng nhau.")
            if not 0 <= midi <= 127:
                raise ValueError(f"Dòng {line}: MIDI phải trong khoảng 0–127.")
            previous_end = end
            yield start, end, midi
    except csv.Error as exc:
        raise ValueError(f"Dòng {reader.line_num}: CSV không hợp lệ. Kiểm tra dấu ngoặc kép.") from exc


def score_melody(rows: list[dict], reference: str) -> list[dict]:
    """Score voiced estimates only against learner-aligned monophonic note intervals."""
    return score_intervals(rows, _reference_notes(reference))


# At 8 kHz the estimator searches lags 8..127. Use whole MIDI
# semitones inside that nominal frequency range.
MIN_TARGET_MIDI, MAX_TARGET_MIDI = 36, 83


def score_intervals(rows: list[dict], notes: Iterable[tuple[float, float, int]]) -> list[dict]:
    result = []
    times = np.array([r["time_s"] for r in rows])
    hz = np.array([r["f0_hz"] for r in rows])
    for start, end, midi in notes:
        left, right = np.searchsorted(times, [start,end])
        supported = MIN_TARGET_MIDI <= midi <= MAX_TARGET_MIDI
        cents = 1200*np.log2(hz[left:right]/(440*2**((midi-69)/12))) if supported else np.empty(0)
        result.append({"start_s": start, "end_s": end, "midi": midi, "voiced_frames": int(right-left),
                       "in_pitch_range": supported,
                       "median_cents": float(np.median(cents)) if len(cents) else None,
                       "within_50_cents_pct": float(100*np.mean(abs(cents)<=50)) if len(cents) else None})
    if not result:
        raise ValueError("Đường giai điệu cần ít nhất một nốt.")
    return result


def pitch_contour(report: Report) -> list[dict]:
    from scipy.signal import correlate, find_peaks, resample_poly
    # Prefer the most energetic channel so opposite-polarity stereo remains usable.
    channel = np.argmax(np.mean(report.samples**2, axis=0))
    divisor = gcd(report.rate, 8000)
    signal = resample_poly(report.samples[:, channel], 8000//divisor, report.rate//divisor)
    rows = []
    for start in range(0, len(signal)-512+1, 256):
        frame = signal[start:start+512]
        frame = frame - frame.mean()
        if np.mean(frame**2) < 1e-6:
            continue
        corr = correlate(frame, frame, method="fft")[511:]
        energy = np.r_[0., np.cumsum(frame**2)]
        delays = np.arange(129)
        norm = np.sqrt(energy[512-delays] * np.maximum(0, energy[-1]-energy[delays]))
        scores = np.divide(corr[:129], norm, out=np.zeros(129), where=norm>0)
        peaks, _ = find_peaks(scores)
        peaks = peaks[(peaks >= 8) & (peaks < 128)]
        if not len(peaks):
            continue
        best = scores[peaks].max()
        eligible = peaks[scores[peaks] >= max(.8, .97*best)]
        if not len(eligible):
            continue
        lag = eligible[0]
        a,b,c = scores[lag-1:lag+2]
        offset = .5*(a-c)/(a-2*b+c) if a-2*b+c else 0.
        frequency = 8000/(lag+offset)
        midi = 69+12*np.log2(frequency/440)
        rows.append({"time_s": (start+256)/8000, "f0_hz": frequency, "midi": round(midi),
                     "cents_from_note": 100*(midi-round(midi)), "periodicity": float(b)})
    return rows


def onset_times(report: Report) -> np.ndarray:
    from scipy.signal import find_peaks
    width = max(1, round(report.rate*.01))
    starts = np.arange(0, len(report.samples), width)
    energy = np.add.reduceat(np.mean(report.samples**2, axis=1), starts)/np.diff(np.r_[starts, len(report.samples)])
    novelty = np.maximum(0, np.diff(np.sqrt(energy), prepend=0.0))
    threshold = max(.001, .05*novelty.max(), 3*np.median(novelty))
    events, _ = find_peaks(np.r_[0, novelty, 0], height=threshold, distance=8)
    return (events-1)*width/report.rate


@dataclass(frozen=True)
class PulseGrid:
    bpm: float
    origin_s: float
    matched: int
    tolerance_s: float
    median_error_s: float


def fit_pulse(times: np.ndarray) -> PulseGrid | None:
    """Fit a constant grid to predominantly consecutive onsets in a tapping exercise."""
    if times.ndim != 1 or len(times) < 4 or not np.isfinite(times).all() or times[0] < 0:
        return None
    intervals = np.diff(times)
    period = float(np.median(intervals))
    if not .25 <= period <= 1.5 or np.any(intervals <= 0):
        return None
    steps = np.rint(intervals / period)
    if np.any((steps < 1) | (steps > 4)) or np.mean(steps == 1) < .75:
        return None
    beat_numbers = np.r_[0., np.cumsum(steps)]
    slope, offset = np.polyfit(beat_numbers, times, 1)
    if not 0.249 <= slope <= 1.501:
        return None
    origin = max(0., float(offset))
    residuals = np.abs(times - (origin + beat_numbers * slope))
    tolerance = min(.05, .10 * slope)
    matched = int(np.count_nonzero(residuals <= tolerance))
    if matched < max(4, .85 * len(times)):
        return None
    return PulseGrid(float(60 / slope), origin, matched, float(tolerance), float(np.median(residuals)))


def transients(report: Report) -> tuple[np.ndarray, float | None]:
    times = onset_times(report)
    grid = fit_pulse(times)
    return times, grid.bpm if grid else None


def note_events(rows: list[dict]) -> list[dict]:
    """Group contiguous, voiced frames with the same nearest MIDI note."""
    events = []
    last_time = -1.
    for row in rows:
        t = row["time_s"]
        if not events or row["midi"] != events[-1]["midi"] or t-last_time > .033:
            events.append({"start_s": t-.016, "end_s":t+.016, "midi":row["midi"]})
        else:
            events[-1]["end_s"] = t+.016
        last_time = t
    return events
