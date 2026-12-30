"""Controlled mixing comparisons for locally synthesized blind listening trials."""
import numpy as np


FREQUENCIES = (125, 500, 2000, 250, 1000, 4000)


def frequency_focus(t: np.ndarray, level: int, answer: int) -> tuple[np.ndarray, np.ndarray, str]:
    """Keep the six components fixed and boost one before common RMS matching."""
    hz = FREQUENCIES[answer]
    boost = (9, 6, 3)[level]
    tones = np.sin(2*np.pi*np.asarray(FREQUENCIES)[:, None]*t)
    first = tones.sum(axis=0)
    second = first + (10**(boost/20)-1)*tones[answer]
    explanation = (f"Ở B, âm {hz} Hz tăng {boost} dB so với năm âm còn lại. "
                   "Hai đoạn đã cân RMS nên hãy so đỉnh này với một đỉnh khác trong phổ của từng đoạn. "
                   "Đây là sáu âm sin riêng lẻ. Khi nghe nhạc thật, các nhạc cụ có thể che nhau.")
    return first, second, explanation


def mono_stereo(t: np.ndarray, hz: float, level: int, answer: int) -> tuple[np.ndarray, np.ndarray, str]:
    """Distribute the upper tone symmetrically in phase without panning or changing pitch."""
    angle = (75, 50, 25)[level]
    phase = np.deg2rad(angle)
    center = np.sin(2*np.pi*hz*t)
    upper = 2*np.pi*3*hz*t
    mono = np.repeat((center + np.sin(upper))[:, None], 2, axis=1)
    stereo = center[:, None] + np.sin(upper[:, None] + np.array([-phase, phase]))
    delta = 20*np.log10(np.cos(phase))
    label = "B" if answer else "A"
    explanation = (f"Đoạn {label} là mono, hai kênh giống nhau. Ở đoạn stereo, âm {3*hz:g} Hz "
                   f"lệch pha {2*angle}° giữa trái và phải. Khi cộng mono, âm này giảm {abs(delta):.1f} dB "
                   f"so với âm {hz:g} Hz. Nghe lại phần cao trước và sau khi cộng. "
                   "Mẫu chỉ thay pha của một âm. Độ rộng bản phối thật còn phụ thuộc cách xếp bè.")
    return (stereo, mono, explanation) if answer else (mono, stereo, explanation)


def dynamics(t: np.ndarray, hz: float, level: int, direction: int) -> tuple[np.ndarray, np.ndarray, str]:
    # Identical note envelopes; only the gain of every second note changes.
    beat = t % .5
    note = np.sin(2*np.pi*hz*t) * np.sin(np.pi*np.minimum(beat/.24, 1.))**2
    strong = t % 1 < .5
    gap_a = 10
    gap_b = gap_a + direction * (8, 5, 2)[level]
    a = note * np.where(strong, 1., 10**(-gap_a/20))
    b = note * np.where(strong, 1., 10**(-gap_b/20))
    explanation = (f"Trong A, nốt mạnh lớn hơn nốt nhẹ {gap_a} dB. Trong B, khoảng chênh là {gap_b} dB. "
                   "Gõ theo bốn nốt và so nốt thứ hai với nốt đầu ở mỗi đoạn. "
                   "Mẫu dùng gain từng nốt để cô lập tương phản động.")
    return a, b, explanation


def delay_tail(t: np.ndarray, hz: float, level: int, direction: int) -> tuple[np.ndarray, np.ndarray, str]:
    rate = round(1 / (t[1] - t[0]))
    step = round(rate * .24)
    position = np.arange(len(t)) - round(.12 * rate)
    repeat = np.maximum(position, 0) // step
    local = (position % step) / rate
    hit = np.sin(2*np.pi*hz*local) * np.sin(np.pi*np.minimum(local/.075, 1.))**2
    hit *= (position >= 0) & (repeat <= 6)
    feedback = .5 + direction * (.28, .17, .08)[level]
    explanation = (f"Khoảng lặp ở cả A và B là 240 ms. Biên độ mỗi tiếng vọng bằng 50% tiếng trước ở A "
                   f"và {feedback:.0%} ở B. Nghe tiếng vọng thứ ba so với nốt gốc. Thử giữ delay time "
                   "và chỉ chỉnh feedback trong FL Studio.")
    return hit * .5**repeat, hit * feedback**repeat, explanation


def panning(t: np.ndarray, hz: float, level: int, direction: int) -> tuple[np.ndarray, np.ndarray, str]:
    signal = np.sin(2*np.pi*hz*t) * (.6 + .4*np.cos(2*np.pi*2*t))
    angle = np.pi/4 + direction * (.55, .30, .12)[level]
    a = np.column_stack((signal, signal)) / np.sqrt(2)
    b = signal[:, None] * [np.cos(angle), np.sin(angle)]
    difference = 20*np.log10(np.tan(angle))
    side = "phải" if direction > 0 else "trái"
    explanation = (f"A có hai kênh bằng nhau. Trong B, RMS kênh {side} cao hơn kênh kia "
                   f"{abs(difference):.1f} dB. Đưa pan về giữa trên Mixer rồi dịch dần về phía vừa nghe. "
                   "Nghe bằng hai kênh riêng để kiểm tra vị trí.")
    return a, b, explanation


def _compressed(t: np.ndarray, hz: float, attack_ms: float, release_ms: float) -> np.ndarray:
    """Exact one-pole gain reduction for two known rectangular input envelopes."""
    # Integer multiples of 10 Hz cross zero at every level transition.
    carrier = np.sin(2 * np.pi * round(hz / 10) * 10 * t)
    loud = np.zeros_like(t, dtype=bool)
    reduction = np.zeros_like(t)
    # The loud segment is 16 dB above threshold. A 4:1 ratio removes 12 dB.
    for start in (.1, 1.1):
        elapsed = t - start
        during = (elapsed >= 0) & (elapsed < .2)
        loud |= during
        initial = reduction[during][0]
        reduction[during] = 12 + (initial - 12) * np.exp(-1000 * elapsed[during] / attack_ms)
        end = 12 + (initial - 12) * np.exp(-200 / attack_ms)
        after = elapsed >= .2
        reduction[after] = end * np.exp(-1000 * (elapsed[after] - .2) / release_ms)
    return carrier * np.where(loud, 1., .15) * 10**(-reduction / 20)


def attack(t: np.ndarray, hz: float, level: int, direction: int) -> tuple[np.ndarray, np.ndarray, str]:
    attack_b = 20 * (5, 2.5, 1.5)[level] ** direction
    explanation = (f"Attack ở A là 20 ms, ở B là {attack_b:.1f} ms. Release giữ ở 80 ms. "
                   "So phần đầu mỗi nốt mạnh với thân nốt. Attack dài hơn cho phần đầu nổi rõ hơn trong mẫu này.")
    return _compressed(t, hz, 20, 80), _compressed(t, hz, attack_b, 80), explanation


def release(t: np.ndarray, hz: float, level: int, direction: int) -> tuple[np.ndarray, np.ndarray, str]:
    release_b = 100 * (4, 2, 1.4)[level] ** direction
    explanation = (f"Release ở A là 100 ms, ở B là {release_b:.1f} ms. Attack giữ ở 5 ms. "
                   "Nghe âm nền trở lại sau hai nốt mạnh ở giây 0,3 và 1,3 của mỗi đoạn. "
                   "Release dài hơn làm mức nền hồi chậm hơn trong mẫu này.")
    return _compressed(t, hz, 5, 100), _compressed(t, hz, 5, release_b), explanation


def mid_eq(t: np.ndarray, hz: float, level: int, direction: int) -> tuple[np.ndarray, np.ndarray, str]:
    # Three isolated bands let the learner compare the middle tone with two fixed references.
    mid = np.sin(2*np.pi*4*hz*t)
    outer = np.sin(2*np.pi*hz*t) + np.sin(2*np.pi*12*hz*t)
    change = direction * (9, 5, 2)[level]
    explanation = (f"Trong B, thành phần {4*hz:g} Hz đổi {change:+d} dB so với hai nốt ngoài. "
                   "Mở WAV trong DAW, xem ba đỉnh phổ và đối chiếu đỉnh giữa với đỉnh thấp. "
                   "Bài này mô phỏng thay đổi mức của một dải bằng ba âm sin.")
    return outer + mid, outer + mid*10**(change/20), explanation


def saturation(t: np.ndarray, hz: float, level: int, direction: int) -> tuple[np.ndarray, np.ndarray, str]:
    signal = np.sin(2*np.pi*hz*t)
    drive = 1.5 * (3, 1.8, 1.3)[level] ** direction
    explanation = (f"Hệ số drive trước hàm tanh đổi từ 1,5 sang {drive:.2f}. "
                   f"Nghe độ gắt và so họa âm {3*hz:g} Hz với âm gốc {hz:g} Hz trên phổ. "
                   "Màu âm thực tế còn phụ thuộc thuật toán của plugin.")
    return np.tanh(1.5 * signal), np.tanh(drive * signal), explanation


def reverb(t: np.ndarray, hz: float, level: int, direction: int) -> tuple[np.ndarray, np.ndarray, str]:
    from scipy.signal import fftconvolve
    rate = round(1 / (t[1]-t[0]))
    pulse = np.sin(2*np.pi*hz*t) * np.sin(np.pi*np.clip((t-.1)/.08, 0, 1))**2
    # Share the same reflections and initial wet gain across the two tails.
    noise = np.random.default_rng(int(hz)).standard_normal(len(t))
    noise[t < .025] = 0

    def wet(decay: float) -> np.ndarray:
        impulse = noise * 10**(-3*t/decay)
        return fftconvolve(pulse, impulse)[:len(t)]

    decay = .8 * (2, 1.55, 1.22)[level] ** direction
    reference = wet(.8)
    gain = .5/np.max(np.abs(reference))
    explanation = (f"Đường bao phản xạ giảm 60 dB sau 0,80 s ở A và {decay:.2f} s ở B. "
                   "So đuôi sau tiếng gõ tại giây 0,5 trong mỗi đoạn. Đây là phản xạ tổng hợp, "
                   "hãy thử thay riêng decay của reverb trong Mixer.")
    return pulse + gain*reference, pulse + gain*wet(decay), explanation


MIXING_EXERCISES = {"Tương phản động": dynamics, "Đuôi delay": delay_tail, "Vị trí stereo": panning,
                    "Attack của compressor": attack, "Release của compressor": release,
                    "EQ dải giữa": mid_eq, "Saturation": saturation, "Đuôi reverb": reverb}
