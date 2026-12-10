"""Bounded time-frequency summaries for comparable reference plots."""
import numpy as np
from scipy.signal import welch

from .audio import Report


def waveform(report: Report, gain_db: float, duration: float) -> dict[str, np.ndarray]:
    samples = report.samples
    step = max(1, int(np.ceil(duration * report.rate / 600)))
    starts = np.arange(0, len(samples), step)
    gain = 10**(gain_db / 20)
    return {
        "start": starts / report.rate,
        "end": np.minimum(starts + step, len(samples)) / report.rate,
        "low": np.minimum.reduceat(samples, starts, axis=0).min(axis=1) * gain,
        "high": np.maximum.reduceat(samples, starts, axis=0).max(axis=1) * gain,
    }


def spectrogram(report: Report, gain_db: float, duration: float, upper_hz: float) -> dict[str, np.ndarray]:
    """Average one-sided power density over channels, windows and display bands."""
    edges = np.linspace(0, upper_hz, 49)
    # Allow enough samples per time cell for a useful frequency estimate on short clips.
    step = max(2048, int(np.ceil(duration * report.rate / 80)))
    blocks = []
    for start in range(0, len(report.samples), step):
        chunk = report.samples[start:start + step]
        hz, psd = welch(chunk, fs=report.rate, nperseg=min(2048, len(chunk)),
                        axis=0, window="hann", detrend=False)
        valid = hz <= upper_hz
        groups = np.minimum(np.searchsorted(edges, hz[valid], side="right") - 1, 47)
        count = np.bincount(groups, minlength=48)
        total = np.bincount(groups, weights=psd[valid].mean(axis=1), minlength=48)
        used = np.flatnonzero(count)
        levels = 10 * np.log10(np.maximum(total[used] / count[used] * 10**(gain_db / 10), 1e-16))
        blocks.append(np.column_stack((np.full(len(used), start / report.rate),
                                       np.full(len(used), (start + len(chunk)) / report.rate),
                                       edges[used], edges[used + 1], levels)))
    return dict(zip(("start", "end", "low", "high", "level"), np.concatenate(blocks).T))
