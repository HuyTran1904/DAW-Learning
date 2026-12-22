"""Short original FL Studio practice contrasts. Timings in milliseconds."""
from collections.abc import Iterable

import numpy as np
from numpy.typing import NDArray

from .midi_listening import Note, synthesize_notes

Audio = NDArray[np.float64]

CUES = {
    "fl-velocity": ("Hi-hat đều", "Nhẹ phách yếu",
                    "Gõ tám lần đều nhau. Trong B, tiếng thứ 2, 4, 6 và 8 nhỏ hơn. Các đầu tiếng vẫn trùng lưới."),
    "fl-piano": ("Bass cùng kick", "Bass vào sau",
                 "Nghe bốn lần kick. Trong B, bass vào sau kick 65 ms. Thử gõ đúng đầu tiếng kick khi chuyển mẫu."),
    "fl-mixer": ("Mức gốc", "Bass giảm 3 dB",
                 "Tắt Cân RMS để so mức gốc. Nghe phần ngân sau mỗi kick. B giảm riêng bass 3 dB và giữ nguyên kick."),
    "fl-sampler": ("Đuôi dài", "Đuôi ngắn",
                   "Nghe ngay trước cú kick thứ hai. B tắt sớm hơn, khoảng lặng dài hơn dù hai cú cách nhau như cũ."),
    "fl-quant": ("Nốt thứ ba sớm", "Căn gần phách",
                 "Đếm bốn nốt, lặp lại một lần. Nốt thứ ba ở mỗi nhóm sớm 80 ms trong A, còn sớm 20 ms trong B."),
    "fl-strum": ("Từ Đô lên Sol", "Từ Sol xuống Đô",
                 "Nghe nốt đầu mỗi hợp âm. A bắt đầu từ Đô, B bắt đầu từ Sol. Hai hướng đều lệch 90 ms giữa các đầu nốt."),
    "fl-chopper": ("Bốn nhát", "Tám nhát",
                   "Gõ bốn phách đều theo A rồi giữ tay ở cùng tốc độ khi bật B. Mỗi phách ở B có hai đầu nốt."),
    "fl-arp": ("Rải đi lên", "Rải đi xuống",
               "Nghe hai nhóm Đô Mi Sol cách nhau một quãng tám. B bắt đầu ở Sol cao và đi xuống theo thứ tự ngược lại."),
    "fl-flam": ("Nét phụ gần", "Nét phụ xa",
                "Bám theo bốn cú snare chính. Tiếng nhẹ đi trước mỗi cú 20 ms ở A và 70 ms ở B. Lúc nào bạn nghe thành hai tiếng?"),
    "fl-pr-limit": ("Vượt quãng tám", "Gấp về quãng dưới",
                    "Nghe nốt thứ 5 đến 8. B hạ riêng bốn nốt này một quãng tám. Nhịp và bốn nốt đầu giữ nguyên."),
    "fl-flip": ("Đô Mi Sol", "Sol Mi Đô",
                "Nghe nốt Sol dài. Khi đảo ngang câu ba nốt, Sol từ cuối chuyển về đầu và vẫn dài gấp đôi."),
    "fl-levels": ("Nhân một nửa", "Trừ 20 điểm",
                  "So hai tiếng trong mỗi cặp. Từ mức 40 và 80%, A còn 20 và 40%, B còn 20 và 60%. Mẫu này dùng biên độ tuyến tính."),
    "fl-articulate": ("Ngắt tiếng", "Liền tiếng",
                      "Hát theo bốn nốt. B kéo dài từng tiếng tới đầu nốt kế tiếp. Nghe các khoảng nghỉ của A biến mất."),
}


def _notes(sid: str, changed: bool) -> Iterable[Note]:
    if sid == "fl-strum":
        for start in (0, 1500):
            for i, pitch in enumerate((67, 64, 60) if changed else (60, 64, 67)):
                yield start + 90*i, 950, pitch, .5
    elif sid == "fl-flip":
        phrase = ((67, 1500), (64, 750), (60, 750)) if changed else ((60, 750), (64, 750), (67, 1500))
        start = 0
        for pitch, duration in phrase:
            yield start, duration, pitch, 1.
            start += duration
    elif sid == "fl-arp":
        notes = (60, 64, 67, 72, 76, 79)
        for i, pitch in enumerate(reversed(notes) if changed else notes):
            yield 500*i, 370, pitch, 1.
    elif sid == "fl-articulate":
        for i, pitch in enumerate((60, 62, 64, 67)):
            yield 750*i, 750 if changed else 325, pitch, 1.
    elif sid == "fl-chopper":
        step = 375 if changed else 750
        for start in range(0, 3000, step):
            yield start, .65*step, 62, 1.
    elif sid == "fl-pr-limit":
        for i, pitch in enumerate((60, 64, 67, 71, 72, 76, 79, 83)):
            yield 375*i, 310, pitch - 12 if changed and i >= 4 else pitch, 1.
    elif sid == "fl-levels":
        for i in range(8):
            yield 375*i, 220, 65, (.6 if changed else .4) if i % 2 else .2
    elif sid == "fl-quant":
        for i in range(8):
            early = (20 if changed else 80) if i % 4 == 2 else 0
            yield 375*i - early, 150, 64, 1.
    else:
        raise ValueError("unknown FL exercise")


def _percussion(sid: str, changed: bool, rate: int) -> Audio:
    # Reuse each hit exactly. Only the documented interval, gain or tail changes.
    rng = np.random.default_rng(35)
    step = 375 if sid == "fl-velocity" else 750
    n = round(rate * step / 1000)
    t = np.arange(n) / rate
    noise = rng.standard_normal(n)
    if sid == "fl-velocity":
        hat = np.diff(noise, prepend=0.) * np.exp(-42*t)
        hit = np.concatenate((hat, hat * (.32 if changed else 1.)))
    elif sid == "fl-flam":
        snare = (.38*noise + np.sin(2*np.pi*190*t)) * np.exp(-24*t)
        main = round(.125*rate)
        grace = main - round((.070 if changed else .020)*rate)
        hit = np.zeros(n)
        hit[main:] = snare[:n-main]
        hit[grace:] += .45 * snare[:n-grace]
    else:
        # A falling pitch transient with the same phase and initial level.
        phase = 55*t + 105*(1-np.exp(-42*t))/42
        decay = (17 if changed else 5) if sid == "fl-sampler" else 20
        hit = np.sin(2*np.pi*phase)*np.exp(-decay*t)
        if sid != "fl-sampler":
            delay = 65 if sid == "fl-piano" and changed else 0
            gain = .48 * (10**(-3/20) if sid == "fl-mixer" and changed else 1.)
            bass = synthesize_notes([(delay, 460, 45, gain)], rate)
            hit += bass[:n]
    hit *= np.clip(np.minimum(np.arange(len(hit)), np.arange(len(hit))[::-1]) / (.002*rate), 0., 1.)
    return np.tile(hit, 4)


def synthesize(sid: str, changed: bool, rate: int) -> Audio:
    if sid in {"fl-velocity", "fl-flam", "fl-piano", "fl-mixer", "fl-sampler"}:
        return _percussion(sid, changed, rate)
    return synthesize_notes(_notes(sid, changed), rate)
