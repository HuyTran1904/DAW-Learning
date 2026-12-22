"""Local pitched teaching signals. Frequencies are synthesis inputs, never estimates of a singer."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

Audio = NDArray[np.float64]
CUES = {
    "fl-tune-note": ("Giữa thấp 30 cent", "Khớp mốc", "Một tiếng mốc 220 Hz ngân suốt. Nghe độ phập phồng ở giây thứ hai. Hai nốt ngoài không đổi."),
    "fl-tune-join": ("Lướt nhanh", "Lướt chậm", "Nghe cách đi từ nốt thấp lên nốt cao quanh giây 1,5. Hai đầu câu giữ cùng cao độ."),
    "fl-tune-vowel": ("Cộng hưởng thấp", "Cộng hưởng cao", "Ngân theo một nốt đều rồi đổi A và B. Vùng họa âm nổi bật thay đổi trong khi tần số cơ bản vẫn là 180 Hz."),
    "fl-tune-slice": ("Cùng cao độ", "Nâng nửa sau", "Hai phần đã được tách ở giữa. B chỉ nâng phần sau hai nửa cung. Việc chia khối tự nó không đổi cao độ."),
    "fl-tune-edge": ("Nhả muộn", "Nhả sớm", "B rút nốt đầu 250 ms, nốt sau vẫn bắt đầu ở giây 1,5. Nghe khoảng nghỉ trước tiếng thứ hai."),
    "fl-tune-scale": ("Bỏ nốt đi qua", "Cho phép nốt đi qua", "Trong B, nốt giữa nằm thấp hơn nốt cuối một nửa cung. Nghe ba nốt của B rồi thử hát lại đường đi khi về A."),
    "fl-tune-pass": ("Giữ thẳng", "Giữ nét luyến", "Ở B chỉ nốt giữa uốn nhẹ lên rồi trở lại. Hai nốt bên cạnh vẫn giữ cùng cao độ như A."),
    "fl-tune-harmony": ("Một bè", "Thêm bè trên", "Giai điệu dưới giữ nguyên. B có thêm một bè phía trên. Tập ngân riêng bè thấp khi chuyển sang B."),
}


@dataclass(frozen=True)
class Phrase:
    lead: Audio
    harmony: Audio | None = None
    envelope_shift: float = 1.
    reference: bool = False


def phrase(sid: str, changed: bool, rate: int) -> Phrase:
    """Zero on a lane denotes silence. Each phrase is exactly three seconds."""
    if sid not in CUES:
        raise ValueError("unknown voice illustration")
    t = np.arange(3 * rate) / rate
    if sid == "fl-tune-join":
        width = .56 if changed else .05
        steps = 4 * np.clip((t-1.5)/width + .5, 0., 1.)
        return Phrase(196 * 2**(steps / 12))
    if sid == "fl-tune-vowel":
        return Phrase(np.full_like(t, 180.), envelope_shift=1.3 if changed else 1.)
    if sid in {"fl-tune-slice", "fl-tune-edge"}:
        if sid == "fl-tune-edge":
            first_end = 1.15 if changed else 1.4
            second = 4
        else:
            first_end = 1.48
            second = 2 if changed else 0
        return Phrase(np.where(t < first_end, 196., np.where(t < 1.5, 0., 196 * 2**(second / 12))))
    index = np.floor(t).astype(int)
    u = t % 1
    def voice(intervals: list[float]) -> Audio:
        return np.where(u < .9, 220 * 2**(np.asarray(intervals)[index] / 12), 0.)
    if sid == "fl-tune-note":
        return Phrase(voice([0, 0 if changed else -.3, 0]), reference=True)
    if sid == "fl-tune-scale":
        return Phrase(voice([0, 1 if changed else 2, 2]))
    if sid == "fl-tune-pass":
        lead = voice([0, 2, 4])
        if changed:
            cents = np.where(index == 1, 42*np.sin(np.pi*np.minimum(u/.9, 1))**2, 0.)
            lead *= 2**(cents/1200)
        return Phrase(lead)
    return Phrase(voice([0, 2, 4]), voice([4, 5, 7]) if changed else None)


def _sing(pitch: Audio, shift: float, rate: int) -> Audio:
    phase = (2*np.pi/rate) * np.cumsum(pitch)
    signal = np.zeros_like(pitch)
    # Combine a fundamental and partials near two broad resonances.
    for harmonic in range(1, 15):
        f = harmonic * pitch
        weight = (1/harmonic + .85*np.exp(-.5*((f-700*shift)/110)**2)
                  + .48*np.exp(-.5*((f-1220*shift)/145)**2))
        signal += weight * np.sin(harmonic * phase)
    edges = np.flatnonzero(np.diff(np.r_[False, pitch > 0, False]))
    gate = np.zeros_like(pitch)
    for start, stop in edges.reshape(-1, 2):
        time = np.arange(stop-start) / rate
        gate[start:stop] = np.minimum(1., np.minimum(time, time[::-1])/.025)
    return signal * gate


def synthesize(sid: str, changed: bool, rate: int) -> Audio:
    example = phrase(sid, changed, rate)
    signal = _sing(example.lead, example.envelope_shift, rate)
    if example.harmony is not None:
        signal += .68 * _sing(example.harmony, 1., rate)
    if example.reference:
        t = np.arange(len(signal)) / rate
        signal += .85 * np.sin(2*np.pi*220*(t + 1/rate)) * np.minimum(1., np.minimum(t, t[::-1])/.025)
    return signal


def guide(sid: str, changed: bool) -> list[list[float]]:
    """One pitch point per 10 ms, evaluated from the same score as the WAV."""
    example = phrase(sid, changed, 100)
    lanes = [example.lead]
    if example.reference:
        lanes.append(np.full_like(example.lead, 220.))
    if example.harmony is not None:
        lanes.append(example.harmony)
    return [lane.round(2).tolist() for lane in lanes]
