"""Original three-second listening studies for MIDI edits, not vendor algorithms."""
from collections.abc import Iterable

import numpy as np
from numpy.typing import NDArray

Audio = NDArray[np.float64]
# Positions and durations in milliseconds, MIDI pitch, linear gain.
Note = tuple[float, float, int, float]

CUES: dict[str, tuple[str, str, str]] = {
    "arp": ("Rải ngân dài", "Rải ngắn",
            "Đếm tám tiếng rải. B giữ nguyên thứ tự và tốc độ nhưng mỗi nốt tắt sớm hơn."),
    "span": ("Liền tiếng", "Ngắt tiếng",
             "Hát theo câu ở A rồi chuyển sang B. Vẫn tám nốt đó, mỗi tiếng ở B chỉ ngân nửa bước."),
    "quantize": ("Đuôi lệch", "Đuôi trên lưới",
                 "Gõ theo tám đầu nốt, nghe khoảng nghỉ sau mỗi tiếng. B kết thúc mỗi nốt sau 250 ms, trên lưới 125 ms."),
    "lfo": ("Nốt thẳng", "Rung cao độ",
            "Nghe một âm La ngân ba giây. B dao động quanh 440 Hz hai vòng mỗi giây mà không đánh lại nốt."),
    "ornament": ("Một cú gõ", "Thêm tiếng phụ",
                 "Gõ theo bốn tiếng chính. B thêm một tiếng nhẹ trước mỗi lần gõ 45 ms."),
    "strum": ("Quạt đều", "Dồn về cuối",
              "Mỗi lượt có hai cú quạt qua bốn nốt. B giữ hai đầu, rút ngắn dần khoảng giữa các tiếng."),
    "warp": ("Tám tiếng đều", "Nhanh dần",
             "Bật lặp. So khoảng đầu và khoảng cuối ở B rồi đổi sang A. Tiếng đầu và cuối vẫn ở cùng vị trí."),
    "shaper": ("Nhấn 1 và 5", "Nhấn 2 và 6",
               "Gõ đều tám lần. Trọng âm ở B muộn hơn một bước, còn vị trí cả tám nốt vẫn như cũ."),
    "rhythm": ("Ba tiếng", "Năm tiếng",
               "Giữ cùng một vòng tám bước. A ở bước 1, 4, 7. B thêm bước 2 và 6. Gõ theo hai tiếng mới."),
    "seed": ("Khoảng rộng", "Khoảng hẹp",
             "Hát theo từng lượt. B chỉ dùng nốt từ Đô đến Sol trong cùng quãng tám. Đây là hai câu soạn sẵn để so âm vực."),
    "shape": ("Đường vòng cung", "Đổi hai cao độ",
              "Hát theo đường lên rồi xuống ở A. Nghe nốt thứ hai và thứ sáu của B. Đây là hai biến thể cố định."),
    "stacks": ("Đô trưởng hai lần", "Đô rồi Fa trưởng",
               "Nghe nốt Đô cao nhất trong cả hai lượt. B đổi hợp âm sau 1,5 giây, nốt Đô vẫn giữ nguyên."),
}


def _events(tool: str, changed: bool) -> Iterable[Note]:
    if tool == "strum":
        offsets = (0, 150, 240, 300) if changed else (0, 100, 200, 300)
        for bar in (0, 1500):
            for offset, note in zip(offsets, (60, 64, 67, 72), strict=True):
                yield bar + offset, 52, note, 1.
        return
    if tool == "stacks":
        yield 0, 3000, 72, .8
        for start in (0, 1500):
            for note in ((53, 57, 60) if changed and start else (60, 64, 67)):
                yield start, 1450, note, 1.
        return
    if tool == "ornament":
        for onset in range(125, 3000, 750):
            if changed:
                yield onset - 45, 32, 76, .45
            yield onset, 85, 76, 1.
        return
    if tool == "rhythm":
        for i in ((0, 1, 3, 5, 6) if changed else (0, 3, 6)):
            yield i * 375, 135, 55, 1.
        return
    for i in range(8):
        t = i * 375
        if tool == "arp":
            yield t, 135 if changed else 335, (60, 64, 67, 72)[i % 4], 1.
        elif tool == "span":
            yield t, 187.5 if changed else 375, (60, 62, 64, 65, 67, 64, 62, 60)[i], 1.
        elif tool == "quantize":
            yield t, 250 if changed else (175, 300, 195, 320)[i % 4], 62, 1.
        elif tool == "warp":
            # Seven gaps from 525 down to 225 ms, total 2625 ms.
            yield (525*i - 25*i*(i-1)) if changed else t, 115, 64, 1.
        elif tool == "shaper":
            yield t, 150, 65, 1. if i % 4 == int(changed) else .33
        elif tool == "seed":
            narrow = (60, 65, 62, 67, 64, 62, 65, 60)
            wide = (60, 72, 62, 76, 64, 55, 65, 60)
            yield t, 290, (narrow if changed else wide)[i], 1.
        elif tool == "shape":
            melody = (60, 65, 64, 67, 69, 64, 64, 62) if changed else (60, 62, 64, 67, 69, 67, 64, 62)
            yield t, 295, melody[i], 1.
        else:
            raise ValueError("unknown MIDI exercise")


def synthesize(tool: str, changed: bool, rate: int) -> Audio:
    if tool == "lfo":
        t = np.arange(rate * 3) / rate
        # Integrate the frequency contour so the carrier keeps a continuous phase.
        phase = 440*t + (10*(1 - np.cos(4*np.pi*t))/(4*np.pi) if changed else 0.)
        return np.sin(2*np.pi*phase) * np.clip(np.minimum(t, t[::-1]) / .012, 0., 1.)
    return synthesize_notes(_events(tool, changed), rate,
                            decay=tool in {"ornament", "shaper", "warp", "rhythm", "strum"})


def synthesize_notes(notes: Iterable[Note], rate: int, *, decay: bool = False) -> Audio:
    signal = np.zeros(rate * 3)
    for start, length, pitch, gain in notes:
        offset = round(rate * start / 1000)
        t = np.arange(round(rate * length / 1000)) / rate
        fade = np.minimum(t, t[::-1])
        envelope = np.sin(np.pi/2 * np.clip(fade / .008, 0., 1.))**2
        if decay:
            envelope *= np.exp(-12*t)
        phase = 2*np.pi * (440 * 2**((pitch-69)/12)) * t
        signal[offset:offset + len(t)] += gain * envelope * (np.sin(phase) + .13*np.sin(2*phase))
    return signal
