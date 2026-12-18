"""Paired synthetic examples with a shared clock and fixed playback gain."""
from io import BytesIO

import numpy as np
import soundfile as sf

RATE = 16000
# Four quarter notes per example at 120 BPM. Empty beats are rests.
Bar = tuple[tuple[int, ...], ...]
C_MAJOR = (48, 55, 60, 64)
G_MAJOR = (43, 55, 59, 67)
TOUCH_BAR: Bar = ((60,), (64,), (67,), (64,))
TOUCH_LESSONS = ("piano_velocity", "piano_gate", "piano_pedal")


def touch_parameters(kind: str, part: int, beat: int) -> tuple[int, int, int]:
    """Velocity, key hold ticks and extra pedal ticks at 480 PPQ."""
    velocity = (100, 60, 100, 60)[beat] if kind == "piano_velocity" and part else 80
    hold = (120, 432)[part] if kind == "piano_gate" else 240
    pedal = 120 if kind == "piano_pedal" and part else 0
    return velocity, hold, pedal


SCORES: dict[str, tuple[Bar, Bar]] = {
    **{kind: (TOUCH_BAR, TOUCH_BAR) for kind in TOUCH_LESSONS},
    "finger_crossing": (((60,), (62,), (64,), (65,)), ((65,), (64,), (62,), (60,))),
    "broken_chords": (((60, 64, 67),)*4, ((60,), (64,), (67,), (64,))),
    "lead_sheet_comp": (((60, 64, 67), (60, 64, 67), (55, 59, 62), (55, 59, 62)),
                        ((60, 64, 67), (), (55, 59, 62), ())),
    "keyboard_timing": (((48, 64), (), (48, 67), ()), ((48,), (64,), (48,), (67,))),
    "bass_808": (((33,), (33,), (37,), (33,)), ((33,), (33,), (36,), (33,))),
    "sample_chop": (((60,), (64,), (67,), (72,)), ((60,), (67,), (64,), (72,))),
    "hook_writing": (((60,), (64,), (67,), (64,)), ((60,), (64,), (67,), (60,))),
    "countermelody": (((64,), (67,), (), ()), ((64,), (67,), (48,), (50,))),
    "transitions": (((55,), (55,), (55,), (72,)), ((55,), (55,), (), (72,))),
    "modes": (((62,), (65,), (69,), (70,)), ((62,), (65,), (69,), (71,))),
    "modulation": (
        (C_MAJOR, (45, 57, 60, 64), (50, 57, 60, 65), G_MAJOR),
        (C_MAJOR, (45, 57, 60, 64), (50, 57, 60, 66), G_MAJOR),
    ),
    "substitution": (
        (C_MAJOR, C_MAJOR, G_MAJOR, C_MAJOR),
        (C_MAJOR, (45, 52, 60, 64), G_MAJOR, C_MAJOR),
    ),
    "improvisation": (((60,), (64,), (67,), ()), ((60,), (), (64,), (67,))),
}

VOCAL_GUIDES = {
    "mic_placement": "B giảm tiếng bụp 80 Hz ở đầu mỗi phách. So phần trầm trước nguyên âm. Mẫu chỉ mô phỏng tiếng bật hơi, không đo vị trí micro.",
    "vocal_eq": "B giảm riêng họa âm 660 Hz khoảng 6 dB. So phổ giữa hai tiếng đầu. Đây là mô phỏng thay đổi màu âm, không phải preset EQ.",
    "de_essing": "B giảm tiếng xì tổng hợp ở đầu mỗi phách. Nghe phần nguyên âm theo sau để kiểm tra mức giữ nguyên. Mẫu không mô phỏng bộ dò của plugin.",
    "delay_throw": "Đếm bốn tiếng ở A. Trong B, chỉ tiếng cuối lặp thêm một lần sau 250 ms. Đo từ đầu tiếng thứ tư đến đầu tiếng lặp.",
    "vocal_arrangement": "A giữ nốt A. B thêm C phía trên trong hai phách cuối. Hát theo từng bè. Mẫu tổng hợp không thể hiện độ lệch giữa hai lần hát.",
}

STEREO_DEMOS = {"polarity", "stereo_width"}

MASTER_GUIDES = {
    "crest_factor": "Hai đoạn có cùng đỉnh mẫu. A có bốn tiếng ngắn, B giữ tiếng lâu hơn. So mức RMS và crest của từng đoạn.",
    "intersample_peak": "Hai tín hiệu 4 kHz có cùng đỉnh mẫu. B lệch pha và được bù biên độ. Xem đỉnh nội suy trước, không cần tăng âm lượng.",
    "limiter_chain": "A tăng 6 dB rồi giới hạn cứng, B đảo thứ tự. Đo đỉnh cuối chuỗi rồi cân mức nghe. Đây là mô hình đơn giản, không có release.",
    "translation": "B hạ thành phần 110 Hz đi 12 dB, giữ 440 Hz. Nghe lại trên hai thiết bị. Mẫu không mô phỏng một loa cụ thể.",
    "export_qc": "Hai đoạn cùng dài hai giây. B mất đuôi từ giây 1,5 của đoạn. Tải riêng từng WAV và nghe nửa giây cuối.",
}

GUIDES = {
    **MASTER_GUIDES,
    "transient_shape": "B giảm đầu mỗi tiếng trống tổng hợp rồi trở lại mức cũ sau 30 ms. So đầu và đuôi riêng.",
    "sidechain": "B mô phỏng bass giảm theo tiếng gõ rồi hồi trong 300 ms. Đây là đường gain dựng sẵn. So khoảng hồi giữa hai phách.",
    "stereo_width": "A có nốt giữa 220 Hz. B thêm nốt 660 Hz ngược cực ở hai kênh. Nghe stereo rồi gộp mono và tìm nốt biến mất.",
    "mix_automation": "B hạ bè 440 Hz khoảng 3 dB ở hai phách giữa, giữ bè trầm. So với phách đầu và cuối.",
    "reference_mix": "Hai mẫu có cùng RMS. B tăng tỷ trọng nốt 110 Hz so với 880 Hz. Đổi thứ tự nghe và đối chiếu phổ.",
    "saturation": "A là sóng sin 220 Hz. B đi qua hàm tanh rồi cân RMS. Nghe màu âm và tìm đỉnh 660 Hz cùng 1100 Hz.",
    **VOCAL_GUIDES,
    "bass_808": "A chơi A–A–C♯–A, B hạ nốt thứ ba xuống C. So phách ba với hợp âm C. Sóng sin chỉ mô phỏng phần cao độ ổn định của bass.",
    "sample_chop": "A có bốn lát C–E–G–C cao. B đổi chỗ hai lát giữa. So từng phách rồi tự cắt từ đoạn A.",
    "hook_writing": "Hát cùng một câu bốn tiếng trên hai mẫu. Nghe nốt kết đổi từ E về C rồi thu lại để kiểm tra độ rõ lời.",
    "countermelody": "A có E–G rồi nghỉ hai phách. B thêm C–D ở âm vực thấp trong chỗ nghỉ. Hát bè cao và gõ theo câu đáp.",
    "transitions": "Đếm bốn phách. Trong B, phách ba im lặng. So vị trí nốt cao đánh dấu đoạn mới ở phách bốn.",
    "modes": "A chơi D–F–A–B♭, B chơi D–F–A–B. So phách bốn rồi thêm nền D để nghe bậc sáu trong ngữ cảnh.",
    "modulation": "A đi qua Dm7, B đi qua D7. Nghe F và F♯ ở phách ba rồi hát theo bè trên tới G. Đây chỉ là câu dẫn ngắn.",
    "substitution": "Đếm phách hai. A giữ C trưởng, B thay bằng Am. Nghe bass rồi kiểm tra hai nốt trên C–E.",
    "piano_velocity": "A đều 80. B đổi thành 100–60–100–60. So phách một và hai. Mẫu chỉ đổi biên độ, nhạc cụ thật có thể đổi cả âm sắc.",
    "piano_gate": "A giữ 125 ms, B giữ 450 ms. Cả hai cách 500 ms giữa các đầu nốt. Đếm đều và nghe khoảng trống trước nốt kế.",
    "piano_pedal": "Hai bản nhả phím sau 250 ms. Ở B pedal giữ thêm 125 ms. So phần ngân trước phách hai. Mẫu không tái tạo cộng hưởng piano thật.",
    "finger_crossing": "A đi lên C–D–E–F, B đi xuống F–E–D–C. Chơi chậm rồi so nốt thứ tư. Âm mẫu không cho biết ngón đã dùng.",
    "broken_chords": "A đánh ba nốt cùng lúc mỗi phách. B rải C–E–G–E. Hát theo nốt của B rồi xem từng cột trong Piano roll.",
    "lead_sheet_comp": "C chiếm hai phách đầu, G chiếm hai phách sau. B để trống phách hai và bốn. Gõ đều qua chỗ nghỉ.",
    "keyboard_timing": "A vào hai tay cùng lúc ở phách một và ba. B chuyển nốt cao sang phách hai và bốn. Đếm đều rồi chơi lại từng tay.",
    "improvisation": "A nghỉ ở phách bốn, B nghỉ ở phách hai. Gõ đều theo nhịp và hát lại ba nốt mỗi câu.",
    "mute": "A có bè trầm và bè cao. Trong B, bè cao bị mute. Nghe phần còn lại và thử mute từng Insert trong Mixer.",
    "gain": "A và B cùng một tín hiệu. B giảm 6 dB toàn kênh. Giữ nguyên âm lượng phát và nghe lại hai đoạn.",
    "octave": "A là 220 Hz, B là 440 Hz. Hát lại khoảng cách rồi đối chiếu hai nốt La cách nhau một quãng tám.",
    "timbre": "Cả hai đoạn giữ nốt 220 Hz. B thêm họa âm 660 Hz. Nghe màu âm rồi vẽ hai thành phần trên phổ.",
    "pulse": "Mỗi đoạn có bốn click ở 120 BPM. B nhấn phách đầu. Đếm bốn phách rồi thử nhấn đúng phách một.",
    "harmony": "A là C trưởng, B là C thứ. Hát theo nốt giữa rồi chơi E và Eb trên bàn phím.",
    "inversion": "A xếp C–E–G, B xếp E–G–C. Nghe nốt thấp nhất rồi so các tên nốt trên Piano roll.",
    "offset": "A có bass và click vào cùng phách. Trong B, mỗi nốt bass vào sau click 80 ms. Gõ theo click để nghe độ lệch.",
    "splice": "Một tone đổi cực tính ở giữa đoạn. A cắt tức thì, B chuyển tiếp trong 10 ms. Nghe quanh giây thứ nhất của mỗi đoạn.",
    "layer": "B giữ bè nền của A và thêm câu đệm ngắn ở phách hai, bốn. Đếm các phách xuất hiện bè mới.",
    "cadence": "A là G7, B là C trưởng. Lắng nghe B lên C và F xuống E rồi thử solo hai đường bè trong Piano roll.",
    "echo": "A phát một nốt ngắn. B thêm hai lần lặp sau 0,3 và 0,6 giây. Đếm các lần lặp khi nốt gốc dừng.",
    "dynamics": "B giữ mức nốt nhẹ và hạ hai nốt mạnh của A. So từng phách để nghe độ tương phản. Đây là ví dụ chỉnh mức nốt thủ công.",
    "polarity": "A có L và R cùng cực tính. B đảo cực kênh R. Thử gộp mono để kiểm tra đoạn B triệt tiêu.",
}


def _vocal_pair(kind: str, t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Four synthetic syllables with an isolated change in each comparison."""
    beat = t % .5
    vowel = np.clip(np.minimum(beat - .08, .22 - beat) / .015, 0, 1)

    def partial(hz: float) -> np.ndarray:
        return np.sin(2 * np.pi * hz * t)

    body = vowel * (.55 * partial(220) + .2 * partial(440) + .12 * partial(1100))
    color = vowel * .4 * partial(660)
    lead = body + color
    if kind == "vocal_eq":
        return lead, body + .5 * color
    if kind == "vocal_arrangement":
        harmony = vowel * .45 * partial(440 * 2 ** (-9 / 12))
        return lead, lead + harmony * (t >= 1)
    if kind == "delay_throw":
        repeat = np.zeros_like(lead)
        delay = RATE // 4
        repeat[-delay:] = .55 * lead[-2 * delay:-delay]
        return lead, lead + repeat
    onset = np.clip(np.minimum(beat - .015, .075 - beat) / .01, 0, 1)
    if kind == "mic_placement":
        consonant = onset * .85 * partial(80)
    elif kind == "de_essing":
        noise = np.random.default_rng(42).standard_normal(len(t))
        spectrum = np.fft.rfft(noise)
        hz = np.fft.rfftfreq(len(t), 1 / RATE)
        spectrum[(hz < 4500) | (hz > 7000)] = 0
        consonant = onset * .55 * np.fft.irfft(spectrum)
    else:
        raise ValueError(kind)
    return lead + consonant, lead + .25 * consonant


def lesson_demo(kind: str, *, mono: bool = False) -> bytes:
    t = np.arange(2 * RATE) / RATE
    beat = t % .5
    envelope = np.minimum(1, np.minimum(t, 2-t) * 75)

    def tone(hz: float) -> np.ndarray:
        return np.sin(2 * np.pi * hz * t)

    def chord(notes: tuple[int, ...]) -> np.ndarray:
        return np.mean([tone(440 * 2 ** ((note-69)/12)) for note in notes], axis=0)

    def render(bar: Bar) -> np.ndarray:
        length = RATE // 2
        ramp = np.minimum(1, np.minimum(beat[:length], .5 - beat[:length]) * 100)
        return np.concatenate([chord(notes)[:length] * ramp if notes else np.zeros(length)
                               for notes in bar])

    base = tone(220)
    pulse = np.exp(-18 * beat)
    click = tone(800) * np.exp(-75 * beat)
    bass = tone(110) * pulse
    a = base
    if kind == "crest_factor":
        a, b = base * np.exp(-12 * beat), base * np.exp(-2 * beat)
        a *= np.max(abs(b * envelope)) / np.max(abs(a * envelope))
    elif kind == "intersample_peak":
        # Quarter-rate sine and a phase-shifted version with equal sampled peaks.
        a = .35 * tone(RATE / 4)
        b = .35 * (tone(RATE / 4) + np.cos(2 * np.pi * RATE / 4 * t))
    elif kind == "limiter_chain":
        source = base * (.3 + pulse)
        gain = 10 ** (6 / 20)
        a = np.clip(source * gain, -.8, .8)
        b = np.clip(source, -.8, .8) * gain
    elif kind == "translation":
        a = tone(110) + .4 * tone(440)
        b = 10 ** (-12 / 20) * tone(110) + .4 * tone(440)
    elif kind == "export_qc":
        a = (base + .5 * tone(330)) * np.exp(-3 * np.maximum(t - 1, 0))
        b = a * np.clip((1.5 - t) / .005, 0, 1)
    elif kind == "transient_shape":
        a = bass + click
        b = a * (.25 + .75 * np.clip((beat - .02) / .01, 0, 1))
    elif kind == "sidechain":
        sustained = tone(110)
        a = sustained + click
        b = sustained * (.2 + .8 * np.minimum(1, beat / .3)) + click
    elif kind == "mix_automation":
        depth = np.clip(np.minimum(t - .5, 1.5 - t) / .05, 0, 1)
        a = tone(110) + tone(440)
        b = tone(110) + tone(440) * 10 ** (-3 * depth / 20)
    elif kind == "reference_mix":
        a = .5 * tone(110) + tone(880)
        b = tone(110) + .5 * tone(880)
    elif kind == "saturation":
        b = np.tanh(2 * base)
    elif kind in STEREO_DEMOS:
        b = base
    elif kind in VOCAL_GUIDES:
        a, b = _vocal_pair(kind, t)
    elif kind in TOUCH_LESSONS:
        def keyboard(part: int) -> np.ndarray:
            output = np.zeros_like(t)
            for i, notes in enumerate(TOUCH_BAR):
                velocity, hold, pedal = touch_parameters(kind, part, i)
                start = i*RATE//2
                count = round((hold+pedal)*RATE/960)
                ramp = np.minimum(1., np.minimum(t[:count], t[count-1]-t[:count])*200)
                output[start:start+count] = chord(notes)[:count]*ramp*velocity/80
            return output
        a, b = keyboard(0), keyboard(1)
        envelope = np.ones_like(t)
    elif kind in SCORES:
        # Each beat already fades at both ends. Keep identical slices interchangeable.
        a, b = map(render, SCORES[kind])
        envelope = np.ones_like(t)
    elif kind == "mute":
        a, b = bass + .45*base, bass
    elif kind == "gain":
        b = base * 10 ** (-6/20)
    elif kind == "octave":
        b = tone(440)
    elif kind == "timbre":
        b = (base + .5*tone(660)) / np.sqrt(1.25)
    elif kind == "pulse":
        a, b = click, click * np.where(t < .5, 1.5, 1)
    elif kind == "harmony":
        a, b = chord((60,64,67)), chord((60,63,67))
    elif kind == "inversion":
        a, b = chord((60,64,67)), chord((64,67,72))
    elif kind == "offset":
        delayed = np.zeros_like(bass)
        delay = round(.08 * RATE)
        delayed[delay:] = bass[:-delay]
        a, b = bass + click, delayed + click
    elif kind == "splice":
        carrier = np.cos(2*np.pi*220*t)
        a = carrier * np.where(t < 1, 1, -1)
        b = carrier * np.clip((1-t)/.005, -1, 1)
    elif kind == "layer":
        a, b = bass, bass + .6*tone(330)*pulse*(t % 1 >= .5)
    elif kind == "cadence":
        a, b = chord((43,55,59,65)), chord((48,55,60,64))
    elif kind == "echo":
        a = base * np.exp(-12*t) * (t < .25)
        b = a + .55*np.roll(a, round(.3*RATE)) + .3*np.roll(a, round(.6*RATE))
    elif kind == "dynamics":
        a = base * pulse * np.where(t % 1 < .5, 1, .25)
        b = base * pulse * np.where(t % 1 < .5, .5, .25)
    else:
        raise ValueError(f"Demo chưa có: {kind}")
    if kind in {"reference_mix", "saturation"}:
        b *= np.linalg.norm(a * envelope) / np.linalg.norm(b * envelope)
    sequence = np.concatenate((a*envelope, np.zeros(RATE//4), b*envelope)) * .24
    if kind in STEREO_DEMOS:
        side = np.zeros_like(sequence)
        if kind == "polarity":
            side[-len(t):] = sequence[-len(t):]
            sequence[-len(t):] = 0
        else:
            side[-len(t):] = .12 * tone(660) * envelope
        if not mono:
            sequence = np.column_stack((sequence + side, sequence - side))
    stream = BytesIO()
    if kind == "polarity":
        # Round both signs symmetrically so exact cancellation survives PCM16 encoding.
        sequence = np.rint(sequence * 32768).astype(np.int16)
    sf.write(stream, sequence, RATE, format="WAV", subtype="PCM_16")
    return stream.getvalue()
