"""Level matching and preview rendering for a local pair of recordings."""
from io import BytesIO
import math

import numpy as np
import soundfile as sf

from .audio import Report


def matching_gains(a: Report, b: Report) -> tuple[float, float] | None:
    """Return dB gains for equal predicted loudness, with 1 dB sample headroom."""
    if a.lufs is None or b.lufs is None:
        return None
    target = min(a.lufs, b.lufs)
    ga, gb = target - a.lufs, target - b.lufs
    highest = max(a.peak * 10**(ga/20), b.peak * 10**(gb/20))
    trim = max(0.0, 20 * math.log10(highest) + 1)
    return ga - trim, gb - trim


def preview(report: Report, gain_db: float) -> bytes:
    output = BytesIO()
    subtype = "FLOAT" if report.peak * 10**(gain_db/20) > 1 else "PCM_24"
    sf.write(output, report.samples * 10**(gain_db/20), report.rate, format="WAV", subtype=subtype)
    return output.getvalue()


def spectrum_pair(a: Report, b: Report, gains: tuple[float, float]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    limit = min(a.frequencies[-1], b.frequencies[-1])
    frequencies = np.union1d(a.frequencies[a.frequencies <= limit], b.frequencies[b.frequencies <= limit])
    def levels(report: Report, gain: float) -> np.ndarray:
        density = np.interp(frequencies, report.frequencies, report.power)
        return 10 * np.log10(np.maximum(density * 10**(gain/10), 1e-16))
    return frequencies, levels(a, gains[0]), levels(b, gains[1])
