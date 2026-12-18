"""Conservative single-stem sustain check. No pitch inferred from the mix."""
from dataclasses import dataclass
from io import BytesIO
import math

import numpy as np
from scipy.signal import correlate, find_peaks, resample_poly
import soundfile as sf

from .audio import Report


@dataclass(frozen=True)
class Sustain:
    hz: float
    cents: float
    original: bytes
    reference: bytes


def _period(frame: np.ndarray) -> float:
    frame = frame - frame.mean()
    if np.mean(frame**2) < 1e-8:
        raise ValueError("Đoạn quá nhỏ hoặc im lặng. Chọn lại phần ngân.")
    corr = correlate(frame, frame, mode="full", method="fft")[len(frame)-1:]
    energy = np.cumsum(np.r_[0., frame**2])
    lags = np.arange(402)
    norm = np.sqrt(energy[len(frame)-lags]*(energy[-1]-energy[lags]))
    scores = corr[:len(lags)] / np.maximum(norm, 1e-16)
    peaks, _ = find_peaks(scores, height=.9)
    if not len(peaks) or not 50 <= peaks[0] <= 400:
        raise ValueError("Chưa tìm được chu kỳ rõ trong khoảng 20–160 Hz. Kiểm tra stem đơn âm.")
    lag = peaks[0]
    left, center, right = scores[lag-1:lag+2]
    shift = .5*(left-right)/(left-2*center+right) if left+right < 2*center else 0.
    return float(8000/(lag+shift))


def compare_sustain(stem: Report, start: float, midi: int) -> Sustain:
    if type(midi) is not int or not 16 <= midi <= 51 or not 0 <= start <= len(stem.samples)/stem.rate-.5:
        raise ValueError("Chọn nốt MIDI 16–51 và nửa giây nằm trọn trong stem 808.")
    first = round(start*stem.rate)
    mono = stem.samples[first:first+round(stem.rate/2)].mean(axis=1)
    divisor = math.gcd(stem.rate, 8000)
    down = resample_poly(mono, 8000//divisor, stem.rate//divisor)
    pitches = [_period(down[i:i+1600]) for i in (0, 800, 1600, 2400)]
    if 1200*math.log2(max(pitches)/min(pitches)) > 25:
        raise ValueError("Cao độ thay đổi trong đoạn. Thử phần ngân sau glide hoặc kiểm tra bằng tai.")
    hz = float(np.median(pitches))
    target = 440*2**((midi-69)/12)
    reference = np.sin(2*np.pi*target*np.arange(len(mono))/stem.rate)

    def preview(signal: np.ndarray) -> bytes:
        out = BytesIO()
        sf.write(out, .16*signal/max(abs(signal).max(), 1e-12), stem.rate, format="WAV", subtype="PCM_24")
        return out.getvalue()

    return Sustain(hz, 1200*math.log2(hz/target), preview(mono), preview(reference))
