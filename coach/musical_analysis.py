"""Conservative monophonic pitch and transient estimates for practice material."""
from math import gcd
import csv
from io import StringIO
import numpy as np
from scipy.signal import correlate, find_peaks, resample_poly

from .audio import Report


def score_melody(rows: list[dict], reference: str) -> list[dict]:
    """Score voiced estimates only against learner-aligned monophonic note intervals."""
    reader = csv.DictReader(StringIO(reference.strip()))
    if reader.fieldnames != ["start_s","end_s","midi"]:
        raise ValueError("Cần ba cột start_s,end_s,midi.")
    result = []
    previous_end = 0.
    times = np.array([r["time_s"] for r in rows])
    hz = np.array([r["f0_hz"] for r in rows])
    for note in reader:
        start, end, midi = float(note["start_s"]), float(note["end_s"]), int(note["midi"])
        if not np.isfinite([start,end]).all() or not previous_end <= start < end or not 0 <= midi <= 127:
            raise ValueError("Nốt phải theo thứ tự thời gian, không chồng nhau; MIDI trong khoảng 0–127.")
        previous_end = end
        left, right = np.searchsorted(times, [start,end])
        cents = 1200*np.log2(hz[left:right]/(440*2**((midi-69)/12)))
        result.append({"start_s": start, "end_s": end, "midi": midi, "voiced_frames": len(cents),
                       "median_cents": float(np.median(cents)) if len(cents) else None,
                       "within_50_cents_pct": float(100*np.mean(abs(cents)<=50)) if len(cents) else None})
    if not result:
        raise ValueError("Đường giai điệu cần ít nhất một nốt.")
    return result


def pitch_contour(report: Report) -> list[dict]:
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


def transients(report: Report) -> tuple[np.ndarray, float | None]:
    width = max(1, round(report.rate*.01))
    starts = np.arange(0, len(report.samples), width)
    energy = np.add.reduceat(np.mean(report.samples**2, axis=1), starts)/np.diff(np.r_[starts, len(report.samples)])
    novelty = np.maximum(0, np.diff(np.sqrt(energy), prepend=0.0))
    threshold = max(.001, .05*novelty.max(), 3*np.median(novelty))
    events, _ = find_peaks(np.r_[0, novelty, 0], height=threshold, distance=8)
    times = (events-1)*width/report.rate
    intervals = np.diff(times)
    regular = intervals[(intervals >= .25) & (intervals <= 1.5)]
    if len(regular) < 3 or len(regular) < .75*len(intervals):
        return times, None
    period = np.median(regular)
    if np.mean(np.abs(regular-period) < .12*period) < .75:
        return times, None
    return times, float(60/period)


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
