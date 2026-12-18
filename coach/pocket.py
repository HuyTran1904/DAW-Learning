"""Match isolated attacks to the same known quarter-note grid on both exports."""
from collections import defaultdict
from math import floor, isfinite
from statistics import median

import numpy as np

from .audio import Report
from .musical_analysis import onset_times


def _groups(times: np.ndarray, bpm: float, origin: float) -> dict[int, list[float]]:
    groups: dict[int, list[float]] = defaultdict(list)
    for time in times:
        index = floor((time-origin)*bpm/60 + .5)
        if index >= 0:
            groups[index].append(float(time))
    return groups


def _measure(groups: dict[int, list[float]], bpm: float, origin: float,
             first: int, window: list[float]) -> dict:
    beats = [origin + i*60/bpm for i in range(first, first+3)]
    attacks = []
    for index in range(first, first+3):
        times = groups.get(index, [])
        if len(times) != 1 or not window[0] <= times[0] < window[1]:
            raise ValueError("Cần đúng một tiếng mỗi phách trên cùng ba phách của A. Kiểm tra tiếng thiếu hoặc thừa.")
        attacks.append(times[0])
    errors = [1000*(time-beat) for time, beat in zip(attacks, beats)]
    return dict(window_s=window, grid_bpm=bpm, grid_origin_s=origin, first_beat=first,
                beats_s=beats, attacks_s=attacks, errors_ms=errors, window_median_ms=median(errors))


def choose_beats(times: np.ndarray, bpm: float, origin: float, duration: float) -> dict | None:
    """Choose three consecutive unambiguous beats, with room for earlier notes on B."""
    groups = _groups(times, bpm, origin)
    period = 60/bpm
    margin = min(period/2, .75)
    for first in sorted(groups):
        left = max(0., origin + first*period - margin)
        right = min(duration, origin + (first+2)*period + margin)
        if right <= origin + (first+2)*period:
            continue
        try:
            return _measure(groups, bpm, origin, first, [left, right])
        except ValueError:
            continue
    return None


def remeasure(report: Report, window: list[float], reference: dict | None) -> dict:
    if not reference or reference.get("window_s") != window:
        raise ValueError("Thiếu mốc ba phách của A.")
    bpm, origin = reference["grid_bpm"], reference["grid_origin_s"]
    return _measure(_groups(onset_times(report), bpm, origin), bpm, origin,
                    reference["first_beat"], window)


def valid_beats(data: dict, bpm: float, origin: float, window: list[float], first: int) -> bool:
    """Verify saved measurements without requiring access to the audio."""
    def numeric(value: object) -> bool:
        return type(value) in (float, int) and -1e6 < value < 1e6 and isfinite(value)

    if (not numeric(bpm) or not 20 <= bpm <= 400 or not numeric(origin) or origin < 0
            or type(first) is not int or not 0 <= first < 10000
            or data.get("grid_bpm") != bpm or data.get("grid_origin_s") != origin
            or data.get("first_beat") != first or data.get("window_s") != window):
        return False
    for field in ("beats_s", "attacks_s", "errors_ms"):
        row = data.get(field)
        if not isinstance(row, list) or len(row) != 3 or not all(map(numeric, row)):
            return False
    for i, (beat, time, error) in enumerate(zip(data["beats_s"], data["attacks_s"], data["errors_ms"])):
        if (not window[0] <= beat < window[1] or not window[0] <= time < window[1]
                or abs(beat - (origin + (first+i)*60/bpm)) > 1e-8
                or floor((time-origin)*bpm/60 + .5) != first+i
                or abs(error-1000*(time-beat)) > 1e-6):
            return False
    return numeric(data.get("window_median_ms")) and data["window_median_ms"] == median(data["errors_ms"])
