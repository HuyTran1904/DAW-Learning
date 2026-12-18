"""Estimate a constant export delay from channel power, without modifying either file."""
from dataclasses import dataclass

import numpy as np
from scipy.signal import correlate

from .audio import Report


@dataclass(frozen=True)
class Clip:
    samples: np.ndarray
    rate: int
    origin: float


@dataclass(frozen=True)
class Alignment:
    a: Clip
    b: Clip
    duration: float

    def times(self, mark: float) -> tuple[float, float]:
        if not 0 <= mark <= self.duration:
            raise ValueError("Mốc ngoài đoạn chung.")
        return self.a.origin + mark, self.b.origin + mark


def align(a: Report, b: Report, delay_ms: float) -> Alignment:
    """Positive delay means the corresponding event occurs later on B."""
    if not np.isfinite(delay_ms):
        raise ValueError("Độ lệch phải là số hữu hạn.")

    def trim(r: Report, ms: float) -> Clip:
        i = round(max(ms, 0) * r.rate / 1000)
        return Clip(r.samples[i:], r.rate, i / r.rate)

    left, right = trim(a, -delay_ms), trim(b, delay_ms)
    duration = min(len(c.samples) / c.rate for c in (left, right))
    if duration < .5:
        raise ValueError("Cần ít nhất 0,5 giây chung sau khi căn.")
    return Alignment(left, right, duration)


@dataclass(frozen=True)
class Estimate:
    delay_ms: int | None
    evidence: str
    limitation: str = "So đường bao theo bước 5 ms trong ±2 giây. Không sửa lệch tempo hay căn pha."
    check: str = "Đổi A/B tại tiếng trống đầu và cuối đoạn. Nếu lệch khác nhau, kiểm tra tempo rồi xuất lại."


def _envelope(r: Report) -> np.ndarray:
    # Round absolute frame boundaries so rates such as 44.1 kHz never drift.
    count = len(r.samples) * 200 // r.rate
    edges = np.rint(np.arange(count + 1) * (r.rate / 200)).astype(int)
    power = np.einsum("ij,ij->i", r.samples[:edges[-1]], r.samples[:edges[-1]], dtype=np.float64)
    rms = np.sqrt(np.add.reduceat(power, edges[:-1]) / (np.diff(edges) * r.samples.shape[1]))
    return np.convolve(rms, np.ones(5) / 5, mode="valid")


def estimate_delay(a: Report, b: Report) -> Estimate:
    if min(len(r.samples) / r.rate for r in (a, b)) < 2:
        return Estimate(None, "Một bản ngắn hơn 2 giây. Chưa đủ thời gian để dò.")
    x, y = _envelope(a), _envelope(b)
    n = min(len(x), len(y))
    # Require at least 60% overlap and one second of evidence per candidate.
    k = min(400, int(.4 * n))
    lags = np.arange(-k, k + 1)
    i, j = np.maximum(-lags, 0), np.maximum(lags, 0)
    size = np.minimum(len(x) - i, len(y) - j)
    cross = correlate(y, x, mode="full", method="fft")[len(x) - 1 + lags]

    def moments(z: np.ndarray, start: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        sums = np.r_[0., np.cumsum(z)]
        squares = np.r_[0., np.cumsum(z*z)]
        total = sums[start + size] - sums[start]
        return total / size, np.sqrt(np.maximum(0., (squares[start + size] - squares[start])
                                                / size - (total / size)**2))

    mx, sx = moments(x, i)
    my, sy = moments(y, j)
    valid = (sx > np.maximum(.0001, .04 * mx)) & (sy > np.maximum(.0001, .04 * my))
    if not valid.any():
        return Estimate(None, "Đường bao quá nhỏ hoặc ít biến thiên để phân biệt các mốc.")
    scores = np.full(len(lags), -np.inf)
    scores[valid] = np.clip(((cross / size - mx * my)[valid] / (sx[valid] * sy[valid])), -1, 1)
    peak = int(np.argmax(scores))
    competitors = scores[(abs(lags - lags[peak]) >= 20) & valid]
    evidence = f"Tương quan đường bao cao nhất {scores[peak]:.2f} trong ±{k*5} ms."
    if scores[peak] < .75 or abs(lags[peak]) == k or not len(competitors):
        return Estimate(None, evidence + " Chưa xác định được mốc đáng tin trong vùng dò.")
    runner = float(competitors.max())
    if scores[peak] - runner < .08:
        return Estimate(None, evidence + f" Mốc khác cách ít nhất 100 ms cũng đạt {runner:.2f}.")
    return Estimate(int(lags[peak] * 5), evidence + f" Mốc cạnh tranh tốt nhất đạt {runner:.2f}.")
