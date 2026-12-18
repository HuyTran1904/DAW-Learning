"""Local, time-resolved comparison of two manually cued passages."""
import csv
from dataclasses import dataclass
from io import StringIO
import math

import numpy as np
from scipy.signal import welch

from .audio import Report

METRICS = {
    "rms": ("RMS", "dBFS", "dB", "Đổi A/B hai lần ở cùng âm lượng thiết bị, nghe độ nổi của cả câu."),
    "crest": ("Crest factor", "dB", "dB", "Nghe phần đầu tiếng trống và phần ngân, rồi kiểm tra đỉnh trên dạng sóng."),
    "bass": ("Năng lượng 20–250 Hz", "%", "điểm %", "Nghe kick và bass, sau đó lọc thấp cả hai ở 250 Hz trong DAW và nghe lại."),
    "side": ("Năng lượng Side", "%", "điểm %", "Chuyển cả hai sang mono và nghe lại vị trí giọng hát cùng nhạc cụ hai bên."),
}
LIMIT = ("Đo trên cửa sổ cùng thời lượng. Khác biệt có thể do phối khí, nhịp hoặc vị trí cắt. "
         "Số đo không xác định bản nào hay hơn.")


@dataclass(frozen=True)
class Reading:
    rms: float | None
    crest: float | None
    bass: float | None
    side: float | None


@dataclass(frozen=True)
class Window:
    start: float
    end: float
    a: Reading
    b: Reading

    def difference(self, metric: str) -> float | None:
        left, right = getattr(self.a, metric), getattr(self.b, metric)
        return None if left is None or right is None else left - right


def _read(report: Report, start: float, end: float, gain: float, ceiling: float) -> Reading:
    data = report.samples[round(start*report.rate):round(end*report.rate)]
    power = float(np.mean(data**2))
    level = 10*math.log10(power) + gain if power else None
    if level is None or level < -60:
        return Reading(level, None, None, None)
    crest = 20*math.log10(float(np.abs(data).max()) / math.sqrt(power))
    side = None
    if data.shape[1] == 2:
        side = float(100*np.mean(((data[:, 0]-data[:, 1])/2)**2)/power)
    hz, density = welch(data, fs=report.rate, axis=0, nperseg=min(len(data), round(report.rate/4)),
                        detrend=False, window="hann")
    total = density[(hz >= 20) & (hz < ceiling)].sum()
    low = density[(hz >= 20) & (hz < 250)].sum()
    bass = float(100*low/total) if total > density.sum()*1e-10 else None
    return Reading(level, crest, bass, side)


def compare_windows(a: Report, b: Report, gains: tuple[float, float], width: float) -> list[Window]:
    if width not in (.5, 1, 2, 4, 8) or not all(math.isfinite(g) for g in gains):
        raise ValueError("Kiểm tra mức nghe và độ dài cửa sổ.")
    duration = min(len(r.samples)/r.rate for r in (a, b))
    ceiling = min(20000, a.rate/2, b.rate/2)
    result = []
    for i in range(math.ceil(duration/width)):
        start = i*width
        end = min(duration, start+width)
        if end-start < .5:
            break
        result.append(Window(start, end, _read(a, start, end, gains[0], ceiling),
                             _read(b, start, end, gains[1], ceiling)))
    return result


def ranked(windows: list[Window], metric: str) -> list[Window]:
    """Exclude quiet passages from suggestions, while retaining measured levels in CSV."""
    if metric not in METRICS:
        raise ValueError("Chọn chỉ số cần so sánh.")
    candidates = [w for w in windows if w.a.crest is not None and w.b.crest is not None
                  and w.difference(metric) is not None]
    return sorted(candidates, key=lambda w: -abs(w.difference(metric) or 0.))


def window_csv(windows: list[Window], starts: tuple[float, float],
               gains: tuple[float, float], ceiling: float) -> bytes:
    output = StringIO()
    writer = csv.writer(output)
    header = ["A_start_s", "A_end_s", "B_start_s", "B_end_s", "A_gain_dB", "B_gain_dB", "band_ceiling_Hz"]
    for name, unit, delta, _ in METRICS.values():
        header.extend([f"A {name} ({unit})", f"B {name} ({unit})", f"A-B {name} ({delta})"])
    writer.writerow([*header, "Giới hạn", "Kiểm tra"])
    for w in windows:
        row: list[float | None] = [round(offset+t, 6) for offset in starts for t in (w.start, w.end)]
        row.extend([*gains, ceiling])
        for key in METRICS:
            row.extend([getattr(w.a, key), getattr(w.b, key), w.difference(key)])
        checks = " ".join(info[3] for key, info in METRICS.items() if w.difference(key) is not None)
        writer.writerow([*row, LIMIT, checks or "Kiểm tra vùng im lặng và mốc bắt đầu trong DAW."])
    return output.getvalue().encode("utf-8-sig")
