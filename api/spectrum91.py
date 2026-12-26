"""Read the same local Welch bins as the analyzer, without a model or storage."""
import numpy as np

from coach.audio import BAND_LIMITS, MAX_SOURCE_SECONDS, analyze, inspect_audio
from .classroom import Model


class BandReading(Model):
    low: int
    high: int
    percent: float | None
    peak_hz: float | None


class BandReport(Model):
    start: float
    duration: float
    spacing: float
    bands: list[BandReading]


def measure_bands(data: bytes, start: float, duration: float) -> BandReport:
    if not (0 <= start <= MAX_SOURCE_SECONDS and 0.5 <= duration <= 10):
        raise ValueError("Invalid interval")
    info = inspect_audio(data)
    if info.container not in {"WAV", "WAVEX"} or info.seconds > MAX_SOURCE_SECONDS:
        raise ValueError("WAV")
    report = analyze(data, start=start, duration=duration)
    rows = []
    for label, (low, high) in BAND_LIMITS.items():
        indices = np.flatnonzero((report.frequencies >= low) & (report.frequencies < high))
        peak = None
        if indices.size:
            top = indices[report.power[indices].argmax()]
            if report.power[top] > 0:
                peak = float(report.frequencies[top])
        rows.append(BandReading(low=low, high=high, percent=report.bands[label], peak_hz=peak))
    return BandReport(start=report.source_start, duration=len(report.samples) / report.rate,
                      spacing=float(report.frequencies[1]), bands=rows)

class LevelReport(Model):
    start: float
    duration: float
    whole: bool
    rms_dbfs: float | None
    sample_dbfs: float | None
    crest_db: float | None
    lufs: float | None
    interpolated_dbfs: float | None
    peak_time: float | None
    rails: int


def measure_levels(data: bytes, start: float, duration: float) -> LevelReport:
    from coach.acoustics import db, interpolated_peak
    info = inspect_audio(data)
    if info.container not in {"WAV", "WAVEX"} or info.seconds > MAX_SOURCE_SECONDS:
        raise ValueError("WAV")
    report = analyze(data, start=start, duration=duration)
    peak4, _, _ = interpolated_peak(report.samples)
    frame = report.peak_location[0] if report.peak_location else 0
    return LevelReport(
        start=report.source_start,
        duration=len(report.samples) / report.rate,
        whole=len(report.samples) == info.frames,
        rms_dbfs=db(report.rms),
        sample_dbfs=db(report.peak),
        crest_db=db(report.peak/report.rms) if report.rms else None,
        lufs=report.lufs,
        interpolated_dbfs=db(peak4),
        peak_time=report.source_start+frame/report.rate if report.peak else None,
        rails=report.rail_hits,
    )
