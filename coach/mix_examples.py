"""Local listening exercises with known signals. No vendor model or user audio."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.signal import butter, fftconvolve, sosfilt

RATE = 24000
SECONDS = 3
Audio = NDArray[np.float64]


@dataclass(frozen=True)
class Comparison:
    first: str
    second: str
    prompt: str


LESSONS = {
    "ff-q-dynamic": Comparison("A · Cắt liên tục", "B · Cắt lúc gắt",
        "Nghe bốn nốt xen kẽ dịu và gắt. So độ sáng của nốt thứ nhất, rồi kiểm tra nốt thứ hai. "
        "B chỉ hạ họa âm cao ở nốt thứ hai và thứ tư bằng tự động hóa."),
    "ff-c-attack": Comparison("A · Vào nén nhanh", "B · Vào nén chậm",
        "Bật cân RMS rồi nghe đầu mỗi tiếng trống so với thân trống. "
        "Chỉ thời gian vào nén thay đổi, từ 1 ms ở A sang 35 ms ở B."),
    "ff-ds-split": Comparison("A · Hạ toàn dải", "B · Hạ riêng dải cao",
        "Nghe âm trầm bên dưới từng tiếng xì. Ở A cả hai cùng giảm. "
        "Ở B chỉ lớp nhiễu cao giảm trong cùng khoảng thời gian."),
    "ff-r-ducking": Comparison("A · Vang đều", "B · Vang né nốt",
        "So phần vang trong lúc nốt đang ngân và ngay sau khi nốt dừng. "
        "B hạ đường vang theo lịch nốt và trả mức cũ trong khoảng nghỉ."),
    "ff-r-decay": Comparison("A · Trầm ngân dài", "B · Trầm tắt nhanh",
        "Tập trung vào cuối mỗi đuôi vang. B làm phần trầm tắt sớm hơn. "
        "Nghe lại phần cao để kiểm tra xem nó có đổi theo không."),
    "ff-r-post": Comparison("A · Vang sáng", "B · Vang tối",
        "Nghe tiếng bật đầu nốt rồi so phần đuôi. B chỉ lọc bớt dải cao "
        "trên đường vang sau khi tạo vang, giữ nguyên tín hiệu khô."),
}


def _tone(t: Audio, hz: int) -> Audio:
    return np.sin(2 * np.pi * hz * t)


def _pulse(t: Audio, start: float, end: float, fade: float = .01) -> Audio:
    return np.clip(np.minimum(t - start, end - t) / fade, 0, 1)


def _compress(signal: Audio, attack: float) -> Audio:
    """Feed-forward gain computer with a peak detector and a fixed 4:1 ratio."""
    rise, fall = np.exp(-1 / (RATE * np.array([attack, .10])))
    level = 0.
    envelope = np.empty_like(signal)
    for i, value in enumerate(abs(signal)):
        alpha = rise if value > level else fall
        level = alpha * level + (1 - alpha) * value
        envelope[i] = level
    return signal * np.maximum(1., envelope / .09) ** (-.75)


def _reverb(sid: str, rng: np.random.Generator) -> tuple[Audio, Audio]:
    t = np.arange(RATE * SECONDS // 2) / RATE
    dry = (_tone(t, 220) + .5 * _tone(t, 330) + .35 * _tone(t, 2640))
    dry *= _pulse(t, 0, .38) * np.exp(-3 * t)
    # A reproducible noise impulse split into disjoint low and high bands.
    # The initial 30 ms contain only the dry attack.
    def tail(band: tuple[int, int]) -> Audio:
        sos = butter(4, band, btype="bandpass", fs=RATE, output="sos")
        ir = sosfilt(sos, rng.standard_normal(len(t))) * _pulse(t, .03, 1.5)
        wet = fftconvolve(dry, ir)[:len(t)]
        wet[t <= .03] = 0  # remove numerical residue before the impulse
        return wet * (.38 / np.std(wet)) * np.exp(-2.5 * t)

    low = tail((150, 450))
    high = tail((1800, 4200))
    wet = low + high
    if sid == "ff-r-ducking":
        changed = wet * (1 - .85 * _pulse(t, 0, .46, .08))
    elif sid == "ff-r-decay":
        changed = low * np.exp(-6 * np.maximum(0, t - .38)) + high
    else:
        changed = sosfilt(butter(2, 1050, fs=RATE, output="sos"), wet)
    fade = _pulse(t, -.1, 1.5, .03)
    return np.tile((dry + wet) * fade, 2), np.tile((dry + changed) * fade, 2)


def _pair(sid: str) -> tuple[Audio, Audio]:
    rng = np.random.default_rng(35)
    t = np.arange(RATE * SECONDS // 4) / RATE
    if sid == "ff-q-dynamic":
        env = _pulse(t, 0, .55, .03)
        core = (_tone(t, 220) + .35 * _tone(t, 440)) * env
        edge = _tone(t, 2640) * env
        strong = core + .25 * edge
        return (np.tile(np.concatenate((core + .055 * edge, strong)), 2),
                np.tile(np.concatenate((core + .22 * edge, strong)), 2))
    if sid == "ff-c-attack":
        drum = (_tone(t, 180) + .45 * rng.standard_normal(len(t))) * np.exp(-9 * t)
        stream = np.tile(drum * _pulse(t, 0, .65, .001), 4)
        return _compress(stream, .001), _compress(stream, .035)
    if sid == "ff-ds-split":
        gate = _pulse(t, .18, .38)
        hiss = sosfilt(butter(4, 5000, btype="highpass", fs=RATE, output="sos"),
                       rng.standard_normal(len(t))) * gate
        voice = (_tone(t, 220) + .3 * _tone(t, 660)) * _pulse(t, 0, .62, .03)
        gain = 1 - .75 * gate
        return np.tile((voice + hiss) * gain, 4), np.tile(voice + hiss * gain, 4)
    return _reverb(sid, rng)


def render(sid: str) -> tuple[NDArray[np.float32], NDArray[np.float32]]:
    if sid not in LESSONS:
        raise ValueError("unknown mix exercise")
    first, second = _pair(sid)
    # One scale for the pair preserves the unchanged part of each exercise.
    gain = .49 / max(abs(first).max(), abs(second).max())
    return (first * gain).astype(np.float32), (second * gain).astype(np.float32)
