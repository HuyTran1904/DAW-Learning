"""Measure only local DSP on deterministic mono PCM at 48 kHz."""
from io import BytesIO
from statistics import median
from time import perf_counter

import numpy as np
import soundfile as sf

from coach.audio import analyze
from coach.musical_analysis import onset_times, pitch_contour


def benchmark(seconds: int, repeats: int = 5) -> None:
    t = np.arange(seconds*48000)/48000
    signal = .15*np.sin(2*np.pi*220*t)*np.exp(-4*(t % .5))
    out = BytesIO()
    sf.write(out, signal, 48000, format="WAV", subtype="PCM_16")
    data = out.getvalue()
    timings = []
    for _ in range(repeats+1):
        start = perf_counter()
        report = analyze(data)
        decoded = perf_counter()
        notes = pitch_contour(report)
        pitched = perf_counter()
        hits = onset_times(report)
        end = perf_counter()
        assert abs(median(row["f0_hz"] for row in notes)-220) < 1
        assert len(hits) == 2*seconds
        timings.append((decoded-start, pitched-decoded, end-pitched))
    print(f"{seconds}s, median ms over {repeats} runs (analyze, pitch, onsets)",
          np.round(1000*np.median(timings[1:], axis=0), 2))


if __name__ == "__main__":
    for duration in (4, 30, 120):
        benchmark(duration)
