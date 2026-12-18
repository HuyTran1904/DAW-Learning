"""Additional deterministic harmony, pulse and production listening exercises."""
from dataclasses import dataclass
from typing import Callable

import numpy as np


Pair = tuple[np.ndarray, np.ndarray, str]


@dataclass(frozen=True)
class Exercise:
    seed: int
    lesson: str
    choices: tuple[str, ...]
    prompt: str
    render: Callable[[np.ndarray, float, int, int], Pair]


def _phrase(t: np.ndarray, root: float, beats: tuple[tuple[int, ...], ...]) -> np.ndarray:
    """Equally spaced notes/chords. Apply a short fade to every boundary."""
    duration = 2 / len(beats)
    result = np.zeros_like(t)
    for i, chord in enumerate(beats):
        inside = (t >= i * duration) & (t < (i + 1) * duration)
        local = t[inside] - i * duration
        fade = np.clip(np.minimum(local, duration - local) / .015, 0, 1)
        result[inside] = fade * sum(np.sin(2 * np.pi * root * 2 ** (n / 12) * local)
                                    for n in chord) / len(chord)
    return result


def triads(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    notes = ((0, 4, 7), (0, 3, 7), (0, 3, 6), (0, 4, 8))[answer]
    ref = _phrase(t, root, ((0,),))
    heard = _phrase(t, root, (notes,))
    return ref, heard, (f"B có bậc ba và bậc năm cách gốc {notes[1]} và {notes[2]} bán âm. "
                        "Mẫu xếp thế gốc. Giữ nốt ở đoạn A làm gốc, đếm lại trên Piano roll "
                        "rồi phát riêng hai khoảng.")


def progression(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    tonic, fourth, dominant, sixth = (
        ((0, 4, 7), (5, 9, 12), (7, 11, 14), (9, 12, 16)),
        ((0, 4, 7), (-7, 0, 9), (-5, 2, 11), (-3, 4, 12)),
        ((0, 4, 7), (0, 5, 9), (-1, 2, 7), (0, 4, 9)),
    )[level]
    middle = (fourth, dominant) if answer == 0 else (dominant, fourth)
    reference = _phrase(t, root, (tonic, fourth, dominant, sixth))
    changed = _phrase(t, root, (tonic, *middle, sixth))
    order = "IV rồi V" if answer == 0 else "V rồi IV"
    return reference, changed, (f"Hai hợp âm giữa B là {order}. I và vi ở hai đầu giữ nguyên. "
                                "Đây là vòng bốn hợp âm trong giọng trưởng, có thể đổi thế đảo. "
                                "Lặp giây 0,5–1,5 rồi chơi lại IV và V để so.")


def mode(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    sixth = 8 + answer
    shape = ((0, 3, 7, sixth), (0, 3, sixth, 7), (0, 3, 7, 10, sixth, 7, 3, 0))[level]
    tonic = np.sin(np.pi * root * t)
    melody = _phrase(t, root, tuple((n,) for n in shape))
    return tonic, melody + .4 * tonic, (f"Nốt thứ {shape.index(sixth)+1} cách gốc của câu {sixth} bán âm. "
                                        "Hai phương án cùng có bậc ba thứ. Hát lại bậc sáu trên nền chủ "
                                        "rồi thử nâng hoặc hạ nửa cung. Một nốt riêng lẻ chưa xác định điệu thức.")


def accent_cycle(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    count = 3 + answer
    # Twelve clicks give either four groups of three or three groups of four.
    pulse = t * 6
    local = pulse % 1
    clicks = np.sin(2 * np.pi * root * 3 * t) * np.sin(np.pi * np.minimum(local * 3, 1)) ** 2
    contrast = (12, 6, 3)[level]
    weights = np.where(pulse.astype(int) % count == 0, 1, 10 ** (-contrast / 20))
    return clicks, clicks * weights, (f"B nhấn mỗi {count} tiếng, mạnh hơn {contrast} dB trước cân RMS. "
                                      "Chỉ có chu kỳ nhấn, chưa đủ xác định số chỉ nhịp. "
                                      "Đếm 12 tiếng và gõ cùng các điểm nhấn.")


def compression(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    gate = np.sin(np.pi * ((t * 2) % 1)) ** 2
    level_db = np.where(t % 1 < .5, 0, -18)
    ratio = (4, 2, 1.4)[level]
    compressed_db = np.where(level_db > -12, -12 + (level_db + 12) / ratio, level_db)
    note = gate * np.sin(2 * np.pi * root * t)
    dry = note * 10 ** (level_db / 20)
    wet = note * 10 ** (compressed_db / 20)
    label = "A" if answer == 0 else "B"
    text = (f"{label} giảm nốt mạnh {12 - 12 / ratio:.1f} dB trước cân RMS. "
            "Mẫu chỉ dùng đường nén tĩnh theo mức từng nốt. So tỷ lệ mạnh và nhẹ "
            "ở phách một và hai, rồi thử lại với compressor có attack và release.")
    return (wet, dry, text) if answer == 0 else (dry, wet, text)


def ducking(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    beat = t % .5
    guide = np.sin(2 * np.pi * 1200 * t) * np.exp(-110 * beat)
    bass = np.sin(np.pi * root * t)
    depth = (12, 6, 3)[level]
    gain = 10 ** (-depth * np.maximum(0, 1 - beat / .25) / 20)
    dry, wet = bass + guide, bass * gain + guide
    label = "A" if answer == 0 else "B"
    text = (f"{label} hạ bass {depth} dB tại mỗi click rồi hồi trong 250 ms trước cân RMS. "
            "Đây là đường gain mô phỏng. Gõ theo click và so nửa đầu với nửa sau của từng phách.")
    return (wet, dry, text) if answer == 0 else (dry, wet, text)


def ninth(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    extension = (14, 13, 15)[answer]
    base = ((0,), (0, 4, 10), (0, 4, 7, 10))[level]
    reference = _phrase(t, root, (base,))
    changed = _phrase(t, root, (base+(extension,),))
    return reference, changed, (f"Nốt thêm cao hơn gốc {extension} bán âm. "
                                "Mẫu đặt nốt màu trên cùng, cách xếp khác có thể làm nó khó nghe hơn. "
                                "Vẽ gốc và nốt trên cùng trong Piano roll, đưa nốt trên về 14 bán âm rồi so lại.")


def guide_tone(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    start, stop = ((11, 12), (17, 16))[answer]
    backing = (((-5,), (0,)), ((-5, 2), (0, 7)), ((-5, 2, 5), (0, 4, 7)))[level]
    first = _phrase(t, root, backing)
    line = _phrase(t, root, ((start,), (stop,)))
    weight = (1., .55, .28)[level]
    label = "bậc VII lên I" if answer == 0 else "bậc IV xuống III"
    return first, first+weight*line, (f"Ở giây 1 của B, bè trên đi từ +{start} tới +{stop} bán âm so với chủ, "
                                      f"{label}. Đây là hai cách dẫn bè trong giọng trưởng. "
                                      "Hát riêng nốt cao nhất hai nửa rồi so với nền A.")


def added_seventh(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    # A and B keep the same ninth and voicing except for the optional seventh.
    base = ((0, 4, 7, 14), (0, 7, 14, 16), (0, 7, 14, 16))[level]
    extra = ((), (11,), (10,))[answer]
    reference = _phrase(t, root, (base,))
    seventh = _phrase(t, root, (extra,)) if extra else np.zeros_like(t)
    weight = (.36, .25, .16)[level]
    clue = ("không thêm bậc bảy", "thêm bậc bảy lớn ở +11 bán âm", "thêm bậc bảy nhỏ ở +10 bán âm")[answer]
    return reference, reference+weight*seventh, (f"B {clue} so với gốc tham chiếu. Cả hai giữ bậc chín. "
        "Mẫu dùng hợp âm trưởng có đủ bậc ba và năm. Tắt bậc bảy trong B nếu có, "
        "rồi nghe lại với A để kiểm tra.")


def splice(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    phase = 2*np.pi*root*(t-1)
    offset = (.7, .36, .19)[level]
    a, b = np.sin(phase+offset), np.sin(phase-offset)
    hard = np.where(t < 1, a, b)
    mix = np.clip((t-.99)/.02, 0, 1)
    smooth = a*(1-mix)+b*mix
    label = "AB"[answer]
    text = (f"{label} cắt thẳng ở giây 1, hai pha cách nhau {2*offset:.2f} radian. "
            "Đoạn kia chuyển tuyến tính trong 20 ms. Đây là hai âm sin. "
            "Lặp quanh giây 1 ở mức nghe nhỏ rồi thử đổi độ dài fade trên hai take.")
    return (hard, smooth, text) if answer == 0 else (smooth, hard, text)


def sibilance(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    # Fixed high-band noise bursts leave the sustained tone unchanged.
    noise = np.random.default_rng(331).normal(size=len(t))
    spectrum = np.fft.rfft(noise)
    hz = np.fft.rfftfreq(len(t), t[1]-t[0])
    spectrum[(hz < 4800) | (hz > 7200)] = 0
    burst = np.fft.irfft(spectrum, n=len(t))*np.clip((.09-abs(t%1-.45))/.02, 0, 1)
    tone = np.sin(2*np.pi*root*t)+.25*np.sin(4*np.pi*root*t)
    db = (12, 7, 3)[level]
    dry, wet = tone+burst, tone+burst*10**(-db/20)
    text = (f"{'AB'[answer]} giảm phần nhiễu 4,8–7,2 kHz đi {db} dB trước cân RMS. "
            "Nhiễu chỉ mô phỏng âm xì. Lặp quanh 0,45 và 1,45 giây rồi so tiếng ngân giữa hai mốc.")
    return (wet, dry, text) if answer == 0 else (dry, wet, text)


def double_timing(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    delay = (-1 if answer == 0 else 1)*(100, 60, 30)[level]
    def syllables(pitch: float, offset: float) -> np.ndarray:
        local = (t-.15-offset) % .5
        gain = np.clip(np.minimum(local, .3-local)/.012, 0, 1)
        return gain*np.sin(2*np.pi*pitch*local)
    lead = syllables(root, 0.)
    same = lead+.65*syllables(root*1.5, 0.)
    shifted = lead+.65*syllables(root*1.5, delay/1000)
    return same, shifted, (f"Trong B, bè cao lệch {delay:+d} ms so với bè thấp ở cả bốn tiếng. "
                           "Âm tổng hợp tách hai bè bằng cao độ. Lặp từ 0 tới 0,5 giây, "
                           "nghe đầu âm cao trước hay sau mốc 0,15 giây rồi so A.")


def oscillator_shape(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    phase = 2*np.pi*root*t
    partials = ((1,), tuple(range(1, 16, 2)), tuple(range(1, 16)), tuple(range(1, 16, 2)))[answer]
    changed = sum(np.sin(h*phase)*((-1)**((h-1)//2)/h**2 if answer == 3 else 1/h) for h in partials)
    clue = ("chỉ có tần số gốc", "có hài lẻ giảm theo 1/n", "có cả hài chẵn và lẻ giảm theo 1/n",
            "có hài lẻ giảm theo 1/n²")[answer]
    return np.sin(phase), changed, (f"B {clue}, gốc {root:g} Hz. Mẫu giới hạn ở hài 15. "
                                    "So với sin ở A, rồi thử cùng cao độ trên bàn synth khi mở bộ lọc.")


def synth_attack(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    local = t % .5
    wave = np.sin(2*np.pi*root*local)*np.clip((.41-local)/.06, 0, 1)
    slower = (260, 145, 85)[level]
    quick = wave*np.minimum(1, local/.04)
    slow = wave*np.minimum(1, local*1000/slower)
    text = (f"{'AB'[answer]} lên đỉnh sau {slower} ms, bên kia 40 ms. "
            "Đây là biên độ tổng hợp đã cân RMS. Lặp phách đầu, so 80 ms đầu với phần ngân "
            "rồi thử thay riêng Attack trên bàn synth.")
    return (slow, quick, text) if answer == 0 else (quick, slow, text)


def lowpass(t: np.ndarray, root: float, level: int, answer: int) -> Pair:
    from scipy.signal import butter, sosfilt
    source = sum(np.sin(2*np.pi*h*root*t)/h for h in range(1, 21))
    cutoff = (600, 1250, 2200)[level]
    rate = 1/(t[1]-t[0])
    dark, bright = (sosfilt(butter(2, hz, fs=rate, output="sos"), source) for hz in (cutoff, 6000))
    text = (f"{'AB'[answer]} lọc thông thấp ở {cutoff} Hz, bên kia 6000 Hz. "
            "Mẫu dùng cùng 20 hài với lọc bậc hai. Nghe phần sáng trên cùng, "
            "rồi hạ riêng tần số lọc trong bàn synth và kiểm tra năng lượng từ 2 kHz.")
    return (dark, bright, text) if answer == 0 else (bright, dark, text)


EXERCISES = {
    "Phân loại hợp âm ba": Exercise(24, "piano_triads", ("Trưởng", "Thứ", "Giảm", "Tăng"),
        "A là nốt gốc. Nghe bậc ba và bậc năm trong hợp âm B.", triads),
    "Thứ tự vòng hợp âm": Exercise(25, "sevenths", ("I – IV – V – vi", "I – V – IV – vi"),
        "A đi I – IV – V – vi. So hai hợp âm ở giữa B với A.", progression),
    "Bậc sáu trong điệu thức": Exercise(26, "modes", ("Thứ tự nhiên", "Dorian"),
        "A là nền chủ. B có bậc ba thứ. Nghe xem bậc sáu cách gốc 8 hay 9 bán âm.", mode),
    "Chu kỳ phách nhấn": Exercise(27, "pulse", ("Nhóm ba", "Nhóm bốn"),
        "A có 12 tiếng đều. Đếm số tiếng từ một nhấn đến trước nhấn kế tiếp trong B.", accent_cycle),
    "Nhận biết nén động": Exercise(28, "compression", ("A được nén", "B được nén"),
        "Hai đoạn đã cân RMS. Đoạn nào có độ chênh giữa nốt mạnh và nhẹ nhỏ hơn?", compression),
    "Nhận biết sidechain": Exercise(29, "sidechain", ("A giảm bass theo click", "B giảm bass theo click"),
        "Lắng nghe nốt trầm dưới mỗi click. Tìm đoạn có bass nhỏ rồi hồi dần trong từng phách.", ducking),
    "Màu bậc chín": Exercise(30, "sevenths", ("Chín trưởng (9)", "Chín giáng (♭9)", "Chín thăng (♯9)"),
        "A là nền. B thêm một nốt trên cùng. So khoảng cách của nốt mới với gốc thấp nhất.", ninth),
    "Hướng giải quyết bè dẫn": Exercise(31, "voice_leading", ("Lên nửa cung", "Xuống nửa cung"),
        "A là nền. Nghe nốt cao nhất được thêm vào B khi đổi hợp âm ở giây 1.", guide_tone),
    "Phân biệt add9 và maj9": Exercise(32, "sevenths", ("add9", "maj9", "9 (bảy át thêm chín)"),
        "A là hợp âm trưởng thêm chín. B có giữ nguyên hay thêm bậc bảy lớn hoặc nhỏ?", added_seventh),
    "Tiếng tách ở mối nối": Exercise(33, "vocal_comp", ("A cắt thẳng", "B cắt thẳng"),
        "Nghe nhỏ. Ở giây 1, đoạn nào có bước nhảy đột ngột giữa hai âm?", splice),
    "Giảm âm xì vocal": Exercise(34, "de_essing", ("A giảm âm xì", "B giảm âm xì"),
        "So hai cụm âm xì với tiếng ngân trong mỗi đoạn. Đoạn nào giảm âm xì?", sibilance),
    "Căn thời điểm bè đôi": Exercise(35, "vocal_edit", ("Bè cao vào sớm", "Bè cao vào muộn"),
        "Trong A hai bè vào cùng lúc. Nghe đầu mỗi tiếng trong B để tìm hướng lệch của bè cao.", double_timing),
    "Dạng sóng synth": Exercise(36, "sound_design", ("Sin", "Vuông", "Răng cưa", "Tam giác"),
        "A là âm sin. B dùng dạng sóng nào ở cùng cao độ?", oscillator_shape),
    "Attack của synth": Exercise(37, "sound_design", ("A lên chậm hơn", "B lên chậm hơn"),
        "Nghe bốn lần nhấn phím. Bên nào cần nhiều thời gian hơn để lên đỉnh?", synth_attack),
    "Lọc thông thấp": Exercise(38, "sound_design", ("A lọc thấp hơn", "B lọc thấp hơn"),
        "Tìm bên có tần số cắt thấp hơn. Chú ý phần hài cao trên cùng một nốt.", lowpass),
}
