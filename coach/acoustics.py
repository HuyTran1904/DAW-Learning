"""Descriptive acoustic measurements. No learned model or external service."""
import numpy as np

from .audio import Report


def db(amplitude: float) -> float | None:
    return float(20 * np.log10(amplitude)) if amplitude > 0 else None


def stereo(report: Report) -> dict:
    if report.samples.shape[1] != 2:
        return {}
    left, right = report.samples.T
    l, r = np.mean(left**2), np.mean(right**2)
    centered = report.samples - report.samples.mean(axis=0)
    norm = np.sqrt(np.sum(centered[:, 0]**2) * np.sum(centered[:, 1]**2))
    mid = np.mean(((left + right)/2)**2)
    side = np.mean(((left - right)/2)**2)
    return {
        "L/R balance (dB, R−L)": db(np.sqrt(r/l)) if l and r else None,
        "Phase correlation": float(np.dot(centered[:, 0], centered[:, 1])/norm) if norm else None,
        "Side energy (%)": float(100*side/(mid+side)) if mid+side else None,
        "Mono fold-down loss (dB)": db(np.sqrt(mid/((l+r)/2))) if l+r and mid else None,
        "Mono fold-down silent": bool(l+r and mid == 0),
    }


INTERPOLATION_GUARD = 32


def interpolated_peak(samples: np.ndarray) -> tuple[float, int, int]:
    from scipy.signal import resample_poly
    """Return amplitude, frame on the 4x grid and zero-based channel."""
    # Process with overlapping guards to preserve the interpolation filter at chunk edges.
    peak = 0.0
    frame = channel = 0
    for start in range(0, len(samples), 65536):
        end = min(start + 65536, len(samples))
        lo = max(0, start-INTERPOLATION_GUARD)
        up = resample_poly(samples[lo:end+INTERPOLATION_GUARD], 4, 1, axis=0)
        block = np.abs(up[(start-lo)*4:(end-lo)*4])
        pos, ch = divmod(int(block.argmax()), block.shape[1])
        if block[pos, ch] > peak:
            peak, frame, channel = float(block[pos, ch]), start*4+pos, ch
    return peak, frame, channel


def acoustic_metrics(report: Report) -> dict:
    hz, power = report.frequencies, report.power
    total = power.sum()
    peak, _, _ = interpolated_peak(report.samples)
    width = max(1, round(.05*report.rate))
    starts = np.arange(0, len(report.samples), width)
    counts = np.diff(np.append(starts, len(report.samples)))
    frame_power = np.add.reduceat(np.mean(report.samples**2, axis=1), starts) / counts
    return {
        "Crest factor (dB)": db(report.peak/report.rms) if report.rms else None,
        "Interpolated peak (dBFS, 4×)": db(peak),
        "DC offset (FS/channel)": report.samples.mean(axis=0).tolist(),
        "Quiet duration (s, RMS < −60 dBFS)": float(counts[frame_power < 1e-6].sum()/report.rate),
        "Spectral centroid (Hz)": float(np.dot(hz,power)/total) if total else None,
        "Spectral rolloff 85% (Hz)": float(hz[np.searchsorted(power.cumsum(), .85*total)]) if total else None,
        "Spectral flatness": float(np.exp(np.mean(np.log(np.maximum(power, 1e-300))))/power.mean()) if total else None,
        **stereo(report),
    }


def loudness_curve(report: Report, seconds: float) -> tuple[np.ndarray, np.ndarray]:
    from pyloudnorm import Meter
    """Ungated K-weighted mean square on complete windows, on a 100 ms grid."""
    width = round(seconds * report.rate)
    if len(report.samples) < width:
        return np.array([]), np.array([])
    weighted = report.samples.copy()
    for stage in Meter(report.rate)._filters.values():
        for channel in range(weighted.shape[1]):
            weighted[:, channel] = stage.apply_filter(weighted[:, channel])
    energy = np.r_[0., np.cumsum((weighted**2).sum(axis=1))]
    starts = np.arange(0, len(weighted)-width+1, max(1, round(.1*report.rate)))
    power = (energy[starts+width] - energy[starts])/width
    levels = np.full(len(power), np.nan)
    active = power > 0
    levels[active] = -.691 + 10*np.log10(power[active])
    return (starts + width)/report.rate, levels
