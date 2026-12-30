"""Measurements on one isolated patch, anchored to a learner-selected note."""
import numpy as np

from .audio import Report


def sound_measurement(skill: str, stem: Report, window: list[float]) -> dict:
    from scipy.signal import welch
    start, end = window
    if not (0 <= start < end <= len(stem.samples)/stem.rate and abs(end-start-.5) < 1e-8):
        raise ValueError("Chọn mốc còn đủ 0,5 giây trong stem.")
    rate = stem.rate
    samples = stem.samples[round(start*rate):round(end*rate)]
    if np.mean(samples**2) < 1e-6:
        raise ValueError("Đoạn này quá nhỏ. Chọn mốc có tiếng rõ trên stem.")
    if skill == "selection":
        freq, spectrum = welch(samples, rate, nperseg=round(.05*rate), axis=0)
        power = spectrum.sum(axis=1)
        total = float(power[(freq >= 80) & (freq < 4000)].sum())
        if total * (freq[1]-freq[0]) / samples.shape[1] < 1e-6:
            raise ValueError("Chưa đủ năng lượng trong dải 80 Hz đến 4 kHz. Chọn một nốt khác.")
        high = float(power[(freq >= 2000) & (freq < 4000)].sum())
        return dict(window_s=window, upper_share_pct=100*(high/total))
    if skill != "design":
        raise ValueError("Chọn bài về âm sắc hoặc envelope.")
    front = float(np.sqrt(np.mean(samples[:round(.1*rate)]**2)))
    tail = float(np.sqrt(np.mean(samples[round(.3*rate):]**2)))
    if front < .001:
        raise ValueError("100 ms đầu quá nhỏ. Kiểm tra điểm bắt đầu nốt.")
    return dict(window_s=window, front_rms=front, tail_rms=tail,
                tail_db=float(20*np.log10(tail/front)) if tail else None)


def sound_text(skill: str, values: dict) -> str:
    if skill == "selection":
        return f"dải 2–4 kHz chiếm {values['upper_share_pct']:.1f}% năng lượng trong 80 Hz–4 kHz"
    if values["tail_db"] is None:
        return "phần 300–500 ms im lặng"
    return f"RMS ở 300–500 ms so với 100 ms đầu là {values['tail_db']:+.1f} dB"
