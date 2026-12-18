"""Time saved measurements and paired analysis on a synthetic stereo export."""
from io import BytesIO
from statistics import median
from time import perf_counter

import numpy as np
import soundfile as sf

from coach.alignment import estimate_delay
from coach.audio import analyze
from coach.version_analysis import version_metrics
from coach.version_pair import comparison_cues


def export(seconds: int, edit: bool) -> bytes:
    rate = 48000
    t = np.arange(seconds * rate) / rate
    signal = .25 * np.sin(2 * np.pi * 200 * t)
    if edit:
        signal[rate:rate + rate // 2] *= .5
        region = slice(2 * rate, 2 * rate + rate // 2)
        signal[region] = .25 * np.sin(2 * np.pi * 880 * t[region])
    output = BytesIO()
    sf.write(output, np.column_stack((signal, signal)), rate, format="WAV", subtype="PCM_16")
    return output.getvalue()


def benchmark(seconds: int, runs: int = 3) -> None:
    first, second = [analyze(export(seconds, edit)) for edit in (False, True)]
    results = []
    for _ in range(runs + 1):
        start = perf_counter()
        version_metrics(first)
        middle = perf_counter()
        level, band = comparison_cues(first, second, (0, 0))
        end = perf_counter()
        assert estimate_delay(first, second).delay_ms is None
        elapsed = perf_counter() - end
        assert level.start == 1.0 and band.start == 2.0
        results.append((middle - start, end - middle, elapsed))
    print(seconds, "s · median ms (store metrics, compare, estimate delay)",
          [round(1000 * median(col), 2) for col in zip(*results[1:])])


if __name__ == "__main__":
    for length in (4, 30, 90):
        benchmark(length)
