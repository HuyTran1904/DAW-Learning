"""Verified A/B comparisons of two user-selected, time-aligned exports."""
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

import numpy as np
import soundfile as sf

from .alignment import Clip
from .audio import BAND_LIMITS, Report, analyze
from .history import database
from .reference import matching_gains
from .version_notes import signal_id


@dataclass(frozen=True)
class Cue:
    name: str
    start: float
    end: float
    evidence: str
    limitation: str
    check: str


def fingerprints(path: Path, first: int, second: int) -> tuple[str, str] | None:
    with database(path) as conn:
        row = conn.execute("""SELECT sa.digest, sb.digest
            FROM versions a JOIN versions b ON a.project=b.project
            JOIN version_signals sa ON sa.version_id=a.id
            JOIN version_signals sb ON sb.version_id=b.id
            WHERE a.id=? AND b.id=? AND a.id!=b.id""", (first, second)).fetchone()
        return (row[0], row[1]) if row else None


def verified_report(data: bytes, expected: str) -> Report:
    report = analyze(data)
    if signal_id(report) != expected:
        raise ValueError("Tín hiệu khác phiên bản đã lưu. Kiểm tra tên và thứ tự hai bản.")
    return report


def preview_gains(a: Report, b: Report, match: bool) -> tuple[float, float]:
    if match:
        gains = matching_gains(a, b)
        if gains is not None:
            return gains
    # Preserve relative levels but keep floating-point files within playback headroom.
    gain = -max(0., 20 * np.log10(max(a.peak, b.peak, .1)) + 1)
    return float(gain), float(gain)


def render_pair(a: Report | Clip, b: Report | Clip, start: float, stop: float,
                gains: tuple[float, float], mono: bool) -> tuple[bytes, bytes]:
    common = min(len(r.samples) / r.rate for r in (a, b))
    if not 0 <= start < stop <= common or stop - start > 8.000001:
        raise ValueError("Đoạn nghe phải nằm trong cả hai tệp và dài tối đa 8 giây.")

    def encode(report: Report | Clip, gain: float) -> bytes:
        x = report.samples[round(start * report.rate):round(stop * report.rate)]
        if not len(x):
            raise ValueError("Đoạn nghe quá ngắn.")
        if mono:
            x = x.mean(axis=1)
        buf = BytesIO()
        sf.write(buf, x * 10 ** (gain / 20), report.rate, format="WAV", subtype="FLOAT")
        return buf.getvalue()

    return encode(a, gains[0]), encode(b, gains[1])


def _shares(samples: np.ndarray, rate: int, edges: list[int]) -> np.ndarray | None:
    window = np.hanning(len(samples))[:, None]
    bins = np.fft.rfft(samples * window, axis=0)
    power = (abs(bins) ** 2).sum(axis=1)
    indices = np.searchsorted(np.fft.rfftfreq(len(samples), 1 / rate), edges)
    bands = np.array([power[i:j].sum() for i, j in zip(indices, indices[1:])])
    total = bands.sum()
    return 100 * bands / total if total > 0 else None


def comparison_cues(a: Report | Clip, b: Report | Clip, gains: tuple[float, float]) -> list[Cue]:
    """Find the largest local level and band-share changes, with separate units."""
    common = min(len(r.samples) / r.rate for r in (a, b))
    if common < .5:
        return []
    starts = [i / 2 for i in range(int(common * 2))]
    if starts[-1] < common - .5:
        starts.append(common - .5)
    limit = min(a.rate, b.rate) // 2
    edges = [20] + [hi for _, hi in BAND_LIMITS.values() if hi <= limit]
    level_point, band_point = None, None
    max_level, max_band = -1., -1.
    for start in starts:
        end = start + .5
        x, y = (r.samples[round(start * r.rate):round(end * r.rate)] for r in (a, b))
        rms_a, rms_b = float(np.sqrt(np.mean(x*x))), float(np.sqrt(np.mean(y*y)))
        if max(rms_a, rms_b) < .001:
            continue
        # The floor is for ranking only. Never display a finite dB reading for silence.
        levels = [20 * np.log10(max(r, 1e-6)) + g for r, g in zip((rms_a, rms_b), gains)]
        change = float(levels[1] - levels[0])
        if abs(change) > max_level:
            max_level = abs(change)
            def label(rms: float, level: float) -> str:
                return f"{level:.2f} dBFS" if rms >= 1e-6 else "dưới sàn đo trước bù mức"
            level_point = Cue("Chênh lệch RMS", start, end,
                              f"RMS khi nghe A {label(rms_a, levels[0])}, B {label(rms_b, levels[1])}.",
                              "Xếp theo chênh lệch tuyệt đối, sàn −120 dBFS. Lệch nhịp cũng làm số đo đổi.",
                              "Lặp cùng phách, kiểm tra automation và cách căn đầu hai bản.")
        if min(rms_a, rms_b) < .001:
            continue
        sa, sb = _shares(x, a.rate, edges), _shares(y, b.rate, edges)
        if sa is None or sb is None:
            continue
        index = int(np.argmax(abs(sb - sa)))
        delta = float(sb[index] - sa[index])
        if abs(delta) > max_band:
            max_band = abs(delta)
            band_point = Cue("Thay đổi tỷ trọng phổ", start, end,
                             f"Dải {edges[index]}–{edges[index+1]} Hz từ {sa[index]:.1f}% "
                             f"đến {sb[index]:.1f}% ({delta:+.1f} điểm phần trăm).",
                             f"So năng lượng trong {edges[0]}–{edges[-1]} Hz. Đổi nốt cũng có thể đổi phổ.",
                             "So ở cùng mức nghe, solo bè nghi ngờ rồi bật lại toàn mix để kiểm tra.")
    return [point for point in (level_point, band_point) if point is not None]
