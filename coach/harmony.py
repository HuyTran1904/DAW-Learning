"""Conservative triad matching for a sustained, isolated keyboard chord."""
from dataclasses import dataclass

import numpy as np

from .audio import Report

NOTE_NAMES = ("C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B")


@dataclass(frozen=True)
class Triad:
    root: str
    quality: str
    notes: tuple[int, ...]


def _notes(samples: np.ndarray, rate: int) -> tuple[int, ...]:
    from scipy.signal import find_peaks
    if np.max(np.mean(samples**2, axis=0)) < 1e-6:
        return ()
    windowed = samples * np.hanning(len(samples))[:, None]
    spectrum = np.fft.rfft(windowed, axis=0)
    power = np.sum(np.abs(spectrum)**2, axis=1)
    peaks, _ = find_peaks(power, height=.04 * power.max())
    if not 3 <= len(peaks) <= 24:
        return ()
    # Tonal peaks must explain most of the signal, including both stereo channels.
    bins = np.unique(np.clip(peaks[:, None] + [-1, 0, 1], 0, len(power)-1))
    if power[bins].sum() < .8 * power.sum():
        return ()
    fundamentals: list[float] = []
    notes = []
    for peak in peaks:
        left, center, right = np.log(np.maximum(power[peak-1:peak+2], np.finfo(float).tiny))
        curvature = left - 2*center + right
        offset = .5*(left-right)/curvature if curvature else 0.
        hz = (peak + offset) * rate / len(samples)
        # A strong upper partial of an already detected lower note is ambiguous.
        ratios = [hz / lower for lower in fundamentals]
        if any(2 <= round(r) <= 12 and abs(r/round(r) - 1) < .012 for r in ratios):
            continue
        midi = 69 + 12*np.log2(hz/440)
        nearest = round(float(midi))
        if not 36 <= nearest <= 96 or abs(midi-nearest) > .30:
            return ()
        fundamentals.append(float(hz))
        notes.append(nearest)
    return tuple(notes)


def sustained_triad(report: Report, start_s: float, end_s: float | None = None) -> Triad | None:
    if not 0 <= start_s < len(report.samples)/report.rate:
        raise ValueError("Mốc bắt đầu cần nằm trong bản thu.")
    start = round(start_s * report.rate)
    stop = start + report.rate
    if end_s is not None:
        if not start_s < end_s:
            raise ValueError("Mốc cuối cần sau mốc đầu.")
        stop = min(stop, round(end_s * report.rate))
    segment = report.samples[start:stop]
    if len(segment) < .6 * report.rate:
        return None
    half = len(segment)//2
    notes = _notes(segment[:half], report.rate)
    classes = {n % 12 for n in notes}
    if len(classes) != 3 or notes != _notes(segment[half:], report.rate):
        return None
    for root in classes:
        intervals = {(n-root) % 12 for n in classes}
        if intervals in ({0, 4, 7}, {0, 3, 7}):
            return Triad(NOTE_NAMES[root], "trưởng" if 4 in intervals else "thứ", notes)
    return None
