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


def spectrogram(report: Report, gain_db: float, duration: float, upper_hz: float,
                mel: bool = False) -> dict[str, np.ndarray]:
    """Average one-sided power density over channels, windows and display bands."""
    edges = np.linspace(0, upper_hz, 49)
    # Allow enough samples per time cell for a useful frequency estimate on short clips.
    step = max(2048, int(np.ceil(duration * report.rate / 80)))
    blocks = []
    for start in range(0, len(report.samples), step):
        chunk = report.samples[start:start + step]
        hz, psd = welch(chunk, fs=report.rate, nperseg=min(2048, len(chunk)),
                        axis=0, window="hann", detrend=False)
        if mel:
            # Triangular filters on the HTK Mel scale. Normalize each band's weights
            # to show average PSD; a band without FFT support stays absent.
            knots = 700*np.expm1(np.linspace(0, np.log1p(upper_hz/700), 50))
            rising = (hz[None, :] - knots[:-2, None])/np.diff(knots)[:-1, None]
            falling = (knots[2:, None] - hz[None, :])/np.diff(knots)[1:, None]
            filters = np.maximum(0, np.minimum(rising, falling))
            used = filters.sum(axis=1) > 0
            centers = knots[1:-1]
            bounds = np.r_[0, (centers[:-1]+centers[1:])/2, upper_hz]
            density = (filters[used] @ psd.mean(axis=1)) / filters[used].sum(axis=1)
            level = 10*np.log10(np.maximum(density * 10**(gain_db/10), 1e-16))
            blocks.append(np.column_stack((np.full(len(level), start/report.rate),
                                           np.full(len(level), (start+len(chunk))/report.rate),
                                           bounds[:-1][used], bounds[1:][used], level)))
            continue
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
