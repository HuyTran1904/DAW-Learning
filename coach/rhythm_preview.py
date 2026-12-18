"""Render an eight-second local excerpt with a sample-aligned metronome."""
from io import BytesIO
from math import ceil, floor, isfinite

import numpy as np
import soundfile as sf

from .audio import Report


def click_preview(report: Report, bpm: float, origin: float, start: float, *,
                  end: float | None = None, common_peak: float | None = None,
                  click_enabled: bool = True) -> bytes:
    duration = len(report.samples) / report.rate
    if not isfinite(bpm) or not 20 <= bpm <= 400:
        raise ValueError("BPM cần nằm trong khoảng 20–400.")
    if not 0 <= origin < duration or not 0 <= start < duration:
        raise ValueError("Mốc grid và vị trí nghe cần nằm trong bản thu.")
    rate = report.rate
    first = min(round(start * rate), len(report.samples) - 1)
    stop = min(first + rate * 8, len(report.samples))
    if end is not None:
        if not start < end <= duration + 1/rate:
            raise ValueError("Mốc cuối nằm ngoài đoạn nghe.")
        stop = min(stop, max(first+1, round(end*rate)))
    mix = report.samples[first:stop].copy()
    source_peak = float(np.abs(mix).max())
    if common_peak is not None:
        source_peak = max(source_peak, common_peak)
    # Leave headroom and use one gain for all channels.
    mix *= .75 / max(1., source_peak)
    t = np.arange(round(.025 * rate)) / rate
    click = np.sin(2*np.pi*1500*t) * np.sin(np.pi*np.arange(len(t))/(len(t)-1))**2
    amplitude = min(.18, .5*source_peak) if source_peak else .12
    if not click_enabled:
        amplitude = 0.
    period = 60 / bpm
    # Include the tail of a click that began just before the excerpt.
    first_beat = max(0, floor(((first-len(click)) / rate - origin) / period))
    last_beat = ceil((stop / rate - origin) / period)
    for beat in range(first_beat, last_beat + 1):
        offset = round((origin + beat*period)*rate) - first
        left, right = max(0, offset), min(len(mix), offset+len(click))
        if left < right:
            mix[left:right] += amplitude * click[left-offset:right-offset, None]
    stream = BytesIO()
    sf.write(stream, mix, rate, format="WAV", subtype="PCM_24")
    return stream.getvalue()
