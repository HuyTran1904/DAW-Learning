"""Local stereo fold-down checks on aligned, unnormalized excerpts."""
from io import BytesIO

import numpy as np
import soundfile as sf

from .audio import Report
from .acoustics import db


def _clip(report: Report, window: list[float]) -> np.ndarray:
    start, end = window
    if report.samples.shape[1] != 2 or not 0 <= start < end <= len(report.samples)/report.rate:
        raise ValueError("Cần WAV stereo chứa trọn đoạn đã chọn.")
    return report.samples[round(start*report.rate):round(end*report.rate)]


def mono_measurement(report: Report, window: list[float]) -> dict:
    samples = _clip(report, window)
    if len(samples) < round(.5*report.rate):
        raise ValueError("Đoạn nghe cần dài ít nhất 0,5 giây.")
    rms = float(np.sqrt(np.mean(samples**2)))
    if rms < .001:
        raise ValueError("Đoạn stereo dưới −60 dBFS RMS. Kiểm tra phần im lặng và điểm xuất.")
    mono = float(np.sqrt(np.mean(samples.mean(axis=1)**2)))
    return dict(window_s=window, stereo_rms=rms, mono_rms=mono, mono_delta_db=db(mono/rms),
                cancelled=mono == 0)


def weakest_mono(report: Report) -> dict | None:
    """Compare complete half seconds and include a final window ending at the last frame."""
    samples = report.samples
    width = round(.5*report.rate)
    if samples.shape[1] != 2 or len(samples) < width:
        return None
    starts = list(range(0, len(samples)-width+1, width))
    if starts[-1] != len(samples)-width:
        starts.append(len(samples)-width)
    levels = []
    for start in starts:
        block = samples[start:start+width]
        levels.append((float(np.mean(block**2)), float(np.mean(block.mean(axis=1)**2))))
    floor = max(1e-6, .05**2*max(power for power, _ in levels))
    candidates = [(mono/power, start) for start,(power,mono) in zip(starts,levels) if power >= floor]
    if not candidates:
        return None
    _, pos = min(candidates)
    return mono_measurement(report, [pos/report.rate, (pos+width)/report.rate])


def mono_preview(report: Report, window: list[float]) -> tuple[bytes, bytes]:
    samples = _clip(report, window)
    samples = samples / max(1., float(np.abs(samples).max())/.9)

    def encode(signal: np.ndarray) -> bytes:
        out = BytesIO()
        sf.write(out, signal, report.rate, format="WAV", subtype="FLOAT")
        return out.getvalue()

    return encode(samples), encode(np.repeat(samples.mean(axis=1, keepdims=True), 2, axis=1))


def describe_mono(values: dict) -> str:
    if values["cancelled"]:
        return "im lặng khi cộng mono"
    return f"{values['mono_delta_db']:+.2f} dB khi cộng mono"
