"""Local stem summaries and descriptive spectral overlap for listening practice."""
from dataclasses import dataclass
from itertools import combinations
import math

import numpy as np

from .audio import BAND_LIMITS, Report
from .acoustics import stereo


@dataclass(frozen=True)
class Stem:
    name: str
    duration: float
    rate: int
    rms_dbfs: float | None
    peak_dbfs: float | None
    lufs: float | None
    bands: dict[str, float | None]
    local_shares: np.ndarray
    stereo_metrics: dict
    level_curve: np.ndarray


WINDOW_SECONDS = 0.25


def window_shares(report: Report) -> np.ndarray:
    """Band percentages for complete, aligned quarter-second cells above -60 dBFS RMS."""
    width = report.rate // 4
    count = len(report.samples) * 4 // report.rate
    result = np.zeros((count, len(BAND_LIMITS)))
    taper = np.hanning(width)
    hz = np.fft.rfftfreq(width, 1 / report.rate)
    masks = [(hz >= lo) & (hz < hi) for lo, hi in BAND_LIMITS.values()]
    for start in range(0, count, 16):
        offsets = np.arange(start, min(start + 16, count)) * report.rate // 4
        chunk = report.samples[offsets[:, None] + np.arange(width)]
        active = np.mean(chunk**2, axis=(1, 2)) >= 1e-6
        power = (np.abs(np.fft.rfft(chunk * taper[None, :, None], axis=1))**2).mean(axis=2)
        power[:, 1:(-1 if width % 2 == 0 else None)] *= 2
        totals = power.sum(axis=1)
        for index, (mask, (_, high)) in enumerate(zip(masks, BAND_LIMITS.values())):
            if high <= report.rate / 2:
                np.divide(100 * power[:, mask].sum(axis=1), totals,
                          out=result[start:start + len(chunk), index], where=active & (totals > 0))
    return result


def summarize(name: str, report: Report) -> Stem:
    def db(value: float) -> float | None:
        return 20 * math.log10(value) if value else None

    starts = (np.arange((len(report.samples)*4-1)//report.rate+1)*report.rate)//4
    energy = np.add.reduceat(np.mean(report.samples**2, axis=1), starts)/np.diff(np.r_[starts, len(report.samples)])
    levels = 10*np.log10(np.maximum(energy, 1e-16))
    return Stem(name, len(report.samples) / report.rate, report.rate,
                db(report.rms), db(report.peak), report.lufs, report.bands, window_shares(report), stereo(report), levels)


@dataclass(frozen=True)
class Overlap:
    first: str
    second: str
    band: str
    first_share: float
    second_share: float


def listening_checks(stems: list[Stem]) -> list[Overlap]:
    """Rank one fully measurable band per pair by the smaller energy share."""
    checks = []
    for first, second in combinations(stems, 2):
        candidates = []
        for band, a in first.bands.items():
            b = second.bands.get(band)
            upper = BAND_LIMITS[band][1]
            if upper <= min(first.rate, second.rate) / 2 and a is not None and b is not None and min(a, b) >= 20:
                candidates.append(Overlap(first.name, second.name, band, a, b))
        if candidates:
            checks.append(max(candidates, key=lambda item: min(item.first_share, item.second_share)))
    return sorted(checks, key=lambda item: min(item.first_share, item.second_share), reverse=True)[:3]


@dataclass(frozen=True)
class TimedCheck:
    first: str
    second: str
    band: str
    start: float
    end: float
    share: float


def timed_checks(stems: list[Stem], *, max_band_hz: float | None = None) -> list[TimedCheck]:
    """Return the strongest sustained shared band per pair, up to three pairs."""
    checks = []
    for a, b in combinations(stems, 2):
        count = min(len(a.local_shares), len(b.local_shares))
        shared = np.minimum(a.local_shares[:count], b.local_shares[:count])
        best = None
        for band, values in zip(BAND_LIMITS, shared.T):
            if max_band_hz is not None and BAND_LIMITS[band][1] > max_band_hz:
                continue
            boundaries = np.flatnonzero(np.diff(values >= 20, prepend=False, append=False))
            for start, end in boundaries.reshape(-1, 2):
                strength = float(values[start:end].mean())
                candidate = TimedCheck(a.name, b.name, band, start * WINDOW_SECONDS, end * WINDOW_SECONDS, strength)
                if best is None or (candidate.end - candidate.start, strength) > (best.end - best.start, best.share):
                    best = candidate
        if best is not None:
            checks.append(best)
    return sorted(checks, key=lambda c: (c.end - c.start, c.share), reverse=True)[:3]
