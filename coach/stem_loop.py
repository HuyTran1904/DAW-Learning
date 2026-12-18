"""Short, synchronized local stem excerpts and band power when summing them."""
from dataclasses import dataclass
from io import BytesIO
import math

import numpy as np
import soundfile as sf

from .audio import BAND_LIMITS
from .stems import WINDOW_SECONDS


@dataclass(frozen=True)
class BandSum:
    start: float
    original_db: float | None
    trimmed_db: float | None


@dataclass(frozen=True)
class Loop:
    clips: tuple[bytes, bytes]
    gain_db: float
    rows: tuple[BandSum, ...]


def _extract(data: bytes, start: float, end: float) -> tuple[np.ndarray, int]:
    # Only read the requested frames from files already verified in the stem overview.
    with sf.SoundFile(BytesIO(data)) as f:
        rate = f.samplerate
        first, last = round(start*rate), round(end*rate)
        if f.channels not in (1, 2) or not 8000 <= rate <= 192000 or last > len(f):
            raise ValueError("Đoạn lặp phải nằm trong cả hai stem đã kiểm tra.")
        f.seek(first)
        samples = f.read(last-first, always_2d=True)
        if len(samples) != last-first or not np.isfinite(samples).all():
            raise ValueError("Không đọc đủ dữ liệu cho đoạn lặp.")
        return samples, rate


def _band_sum(x: np.ndarray, y: np.ndarray, rate: int, band: str, start: float) -> BandSum:
    low, high = BAND_LIMITS[band]
    window = np.hanning(len(x))[:, None]
    hz = np.fft.rfftfreq(len(x), 1/rate)
    bins = (hz >= low) & (hz < high)

    def spectrum(samples: np.ndarray) -> np.ndarray:
        return np.fft.rfft(samples*window, axis=0)[bins]

    a, b = spectrum(x), spectrum(y)
    pa, pb = (float(np.sum(np.abs(s)**2)) for s in (a, b))
    # One-sided power excluding DC and Nyquist. Skip quiet bands below -60 dBFS.
    floor = 1e-6 * len(x) * np.sum(window**2) * x.shape[1] / 2
    if min(pa, pb) < floor:
        return BandSum(start, None, None)
    baseline = pa + pb

    def relative(scale: float) -> float:
        power = float(np.sum(np.abs(a + b*scale)**2))
        return 10 * math.log10(max(power/baseline, 1e-12))

    return BandSum(start, relative(1.), relative(10**(-3/20)))


def stem_loop(first: bytes, second: bytes, start: float, end: float, band: str) -> Loop:
    """Both gain scenarios share the original sum-of-powers reference."""
    if (not 0 <= start < end <= 1250 or not WINDOW_SECONDS-1e-9 <= end-start <= 4+1e-9
            or band not in BAND_LIMITS):
        raise ValueError("Chọn một dải và đoạn chung dài từ 0,25 đến 4 giây.")
    a, ra = _extract(first, start, end)
    b, rb = _extract(second, start, end)
    if BAND_LIMITS[band][1] > min(ra, rb)/2:
        raise ValueError("Dải vượt giới hạn tần số của stem.")
    if a.shape[1] != b.shape[1]:
        a, b = (np.broadcast_to(s, (len(s), 2)) for s in (a, b))
    rows = []
    if ra == rb:
        for i in range(int((end-start+1e-9)/WINDOW_SECONDS)):
            lo = round((start + i*WINDOW_SECONDS)*ra) - round(start*ra)
            hi = round((start + (i+1)*WINDOW_SECONDS)*ra) - round(start*ra)
            rows.append(_band_sum(a[lo:hi], b[lo:hi], ra, band, start + i*WINDOW_SECONDS))
    gain = .85 / max(.85, float(np.max(abs(a))) + float(np.max(abs(b))))

    def encode(samples: np.ndarray, rate: int) -> bytes:
        output = BytesIO()
        sf.write(output, samples*gain, rate, format="WAV", subtype="FLOAT")
        return output.getvalue()

    return Loop((encode(a, ra), encode(b, rb)), 20*math.log10(gain), tuple(rows))
