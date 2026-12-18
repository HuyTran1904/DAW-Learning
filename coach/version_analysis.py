"""Compact numeric evidence for saved exports and bounded listening comparisons."""
from dataclasses import dataclass

import numpy as np

from .acoustics import db, interpolated_peak, stereo
from .audio import Report
from .mono_check import weakest_mono

Metrics = dict[str, float | int | None]
PEAK = "Interpolated peak (dBFS, 4×)"
PEAK_TIME = "Interpolated peak (s)"
CREST = "Crest factor (dB)"
CANCELLED = "Mono cancellation in window (1=yes)"
FOLD = "Weakest mono change (dB)"
FOLD_TIME = "Weakest mono start (s)"
HOT = "Loudest 400 ms RMS (dBFS)"
HOT_TIME = "Loudest 400 ms start (s)"
RAILS = "Rail hits (samples)"
SAMPLE = "Sample peak (dBFS)"
SAMPLE_TIME = "First sample peak (s)"
LUFS = "Integrated loudness (LUFS)"


def window_power(samples: np.ndarray, width: int, hop: int) -> tuple[np.ndarray, np.ndarray]:
    """Mean square over complete windows, including one ending at the final frame."""
    if width < 1 or hop < 1 or len(samples) < width:
        raise ValueError("Vùng đo phải nằm trong đoạn nhạc.")
    starts = np.arange(0, len(samples) - width + 1, hop)
    if starts[-1] != len(samples) - width:
        starts = np.append(starts, len(samples) - width)
    # Sum only the active blocks to avoid cancellation after a very loud section.
    power = np.array([np.mean(samples[i:i + width] ** 2) for i in starts])
    return starts, power


def version_metrics(report: Report) -> Metrics:
    rate = report.rate
    peak, frame, _ = interpolated_peak(report.samples)
    values: Metrics = {PEAK: db(peak), PEAK_TIME: frame / (4 * rate) if peak else None,
                       CREST: db(report.peak / report.rms) if report.rms else None}
    width = round(.4 * rate)
    if report.peak and len(report.samples) >= width:
        starts, power = window_power(report.samples, width, round(.1 * rate))
        index = int(power.argmax())
        values[HOT] = db(float(np.sqrt(power[index])))
        values[HOT_TIME] = float(starts[index] / rate)
    if report.samples.shape[1] == 2:
        spatial = stereo(report)
        for key in ("Phase correlation", "Side energy (%)", "Mono fold-down loss (dB)"):
            values[key] = spatial[key]
        mono = weakest_mono(report)
        if mono:
            values.update({CANCELLED: int(mono["cancelled"]), FOLD: mono["mono_delta_db"],
                           FOLD_TIME: mono["window_s"][0]})
    return values


@dataclass(frozen=True)
class ListeningPoint:
    skill: str
    title: str
    start: float
    end: float
    evidence: str
    limitation: str
    check: str


def listening_points(metrics: Metrics) -> list[ListeningPoint]:
    duration = metrics.get("Duration (s)")
    if duration is None or duration <= 0:
        return []
    points = []

    def add(skill: str, title: str, position: float | None, length: float, evidence: str,
            limitation: str, check: str) -> None:
        if position is None or not 0 <= position < duration:
            return
        points.append(ListeningPoint(skill, title, position, min(position + length, duration),
                                     evidence, limitation, check))

    if SAMPLE in metrics and metrics[SAMPLE] is None:
        add("signal_flow", "Kiểm tra tín hiệu", 0, 2, "Đỉnh mẫu bằng 0 FS.",
            "Số đo chưa xác định kênh bị tắt hay vùng xuất trống.",
            "Kiểm tra meter từ Insert đến Master rồi mở lại cùng đoạn trên bản xuất mới.")
        return points
    sample = metrics.get(SAMPLE)
    hits = metrics.get(RAILS)
    if sample is not None and hits:
        add("gain_staging", "Đỉnh mẫu", metrics.get(SAMPLE_TIME), .05,
            f"Đỉnh mẫu {sample:.2f} dBFS. Toàn tệp có {hits} mẫu chạm ngưỡng.",
            "Mốc này là đỉnh đầu tiên đạt mức lớn nhất, không định vị mọi mẫu chạm ngưỡng.",
            "Nghe quanh đỉnh, kiểm tra gain từng bus trong Mixer và xuất lại để so số mẫu chạm ngưỡng.")
    mono, start = metrics.get(FOLD), metrics.get(FOLD_TIME)
    if metrics.get(CANCELLED) or mono is not None:
        change = "Triệt tiêu hoàn toàn" if metrics.get(CANCELLED) else f"Mức RMS đổi {mono:+.2f} dB"
        add("stereo_width", "Gộp mono", start, .5, f"{change} khi lấy trung bình L và R.",
            "Chỉ so các cửa sổ 0,5 giây đủ tín hiệu. Giảm mức có thể đến từ cách đặt bè.",
            "Nghe stereo rồi mono ở cùng mốc. Tắt từng lớp stereo và kiểm tra bè chính còn rõ.")
    peak = metrics.get(PEAK)
    if peak is not None and sample is not None:
        add("intersample_peak", "Đỉnh nội suy", metrics.get(PEAK_TIME), .01,
            f"Nội suy 4× đạt {peak:.2f} dBFS, chênh {peak - sample:+.2f} dB so với đỉnh mẫu.",
            "Đây là ước lượng. Đỉnh cao không tự chứng minh có méo nghe được.",
            "Đặt meter true peak sau limiter, nghe cùng mốc và đo lại tệp đã chuyển định dạng.")
    rms = metrics.get(HOT)
    if rms is not None:
        add("crest_factor", "Đoạn RMS cao nhất", metrics.get(HOT_TIME), .4,
            f"RMS {rms:.2f} dBFS trong 400 ms.",
            "Cửa sổ cách nhau 100 ms và có thêm đoạn cuối. RMS không đo độ lớn cảm nhận.",
            "So với đoạn trước ở cùng mức phát, rồi bypass xử lý bus để nghe lại đầu âm.")
    return points


def priority_skill(metrics: Metrics) -> str | None:
    if SAMPLE in metrics and metrics[SAMPLE] is None:
        return "signal_flow"
    if metrics.get(RAILS):
        return "gain_staging"
    if metrics.get(CANCELLED) or (metrics.get(FOLD) is not None and metrics[FOLD] <= -6):
        return "stereo_width"
    if metrics.get(PEAK) is not None and metrics[PEAK] > 0:
        return "intersample_peak"
    return None
