"""Local listening exercises with known signals. No vendor model or user audio."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from . import arrangement_listening as arrangement
from . import fl_listening, fl_mix_listening, fl_rhythm_listening, fl_vocal_listening, harmony_listening
from .score_example import Contrast, OCTAVE
from .chord_search import NINTH_CHAPTERS
from .midi_listening import CUES, synthesize

RATE = 24000
SECONDS = 3
Audio = NDArray[np.float64]


@dataclass(frozen=True)
class Comparison:
    first: str
    second: str
    prompt: str


LESSONS = {
    **{sid: Comparison("A · " + first, "B · " + second, prompt)
       for sid, (first, second, prompt) in fl_vocal_listening.CUES.items()},
    **{sid: Comparison("A · " + first, "B · " + second, prompt)
       for sid, (first, second, prompt) in fl_rhythm_listening.CUES.items()},
    **{sid: Comparison("A · " + first, "B · " + second, prompt)
       for sid, (first, second, prompt) in fl_mix_listening.CUES.items()},
    **{sid: Comparison("A · " + first, "B · " + second, prompt)
       for sid, (first, second, prompt) in arrangement.CUES.items()},
    **{sid: Comparison("A · " + first, "B · " + second, prompt)
       for sid, (first, second, prompt) in fl_listening.CUES.items()},
    "lm-19-tone": Comparison("A · " + OCTAVE.a.name, "B · " + OCTAVE.b.name, OCTAVE.prompt),
    **{sid: Comparison("A · " + study.a.name, "B · " + study.b.name, study.prompt)
       for sid, study in harmony_listening.STUDIES.items()},
    **{"live-midi-" + tool: Comparison("A · " + first, "B · " + second, prompt)
       for tool, (first, second, prompt) in CUES.items()},
    "aud-chirp": Comparison("A · Tuyến tính", "B · Logarit",
        "Cả hai đi từ 200 đến 800 Hz. Nghe tới 1,5 giây. A đã lên 500 Hz, còn B ở 400 Hz."),
    "aud-noise-colour": Comparison("A · Nhiễu trắng", "B · Nhiễu hồng",
        "Để mức nghe nhỏ, bật cân RMS rồi so tiếng xì cao. Hai bản cùng dùng một mẫu ngẫu nhiên, B nhấn phần thấp hơn."),
    "aud-tone-colour": Comparison("A · Sóng sin", "B · Sóng vuông giới hạn",
        "Hát theo nốt 220 Hz. Thử giữ cao độ đó khi B thêm các họa âm lẻ đến bậc 15."),
    "aud-tremolo": Comparison("A · Hai lần mỗi giây", "B · Năm lần mỗi giây",
        "Gõ theo các lần âm phồng lên. Nốt 330 Hz giữ nguyên, chỉ tốc độ rung mức âm thay đổi."),
    "aud-reverse": Comparison("A · Phát thuận", "B · Phát ngược",
        "Bật lặp. Tìm chỗ tiếng gõ bật mạnh rồi theo dõi xem phần ngân đến trước hay sau nó."),
    "aud-echo-gap": Comparison("A · Trễ 0,25 giây", "B · Trễ 0,5 giây",
        "Gõ theo ba tiếng đầu. Cả hai đều giữ 60% biên độ sau mỗi lần lặp, nhưng B thưa hơn."),
    "aud-wah": Comparison("A · Quét 1 Hz", "B · Quét 2 Hz",
        "Nghe lúc tiếng sáng lên rồi tối lại trên cùng một nốt. B quét qua các họa âm nhanh gấp đôi."),
    "aud-hard-clip": Comparison("A · Sin sạch", "B · Xén cứng",
        "Bật cân RMS và kiểm tra tiếng ráp trên nốt 250 Hz. B hạ ngưỡng xén xuống một nửa biên độ đỉnh."),
    "aud-speed-pitch": Comparison("A · Tốc độ gốc", "B · Gấp đôi",
        "Để trình phát ở 1×. B đọc nhanh gấp đôi, nốt cao hơn một quãng tám và tiếng thứ hai tới sớm hơn. "
        "Phần còn lại là khoảng nghỉ."),
    "unsw-beats": Comparison("A · Lệch 2 Hz", "B · Lệch 5 Hz",
        "Một đường sin giữ ở 440 Hz. Đường kia là 442 Hz ở A và 445 Hz ở B. Đếm số lần âm phồng trong một giây."),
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
    from scipy.signal import butter, fftconvolve, sosfilt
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


def _aural_pair(sid: str, rng: np.random.Generator) -> tuple[Audio, Audio]:
    """Known listening cues, not replicas of an editor's effect algorithms."""
    t = np.arange(RATE * SECONDS) / RATE
    gate = _pulse(t, 0, SECONDS, .015)
    if sid == "aud-chirp":
        # Integrate instantaneous Hz to obtain cycles, then convert to radians.
        slope = np.log(4.) / SECONDS
        linear = 200 * t + 300 * t**2 / SECONDS
        logarithmic = 200 * np.expm1(slope * t) / slope
        return np.sin(2*np.pi*linear)*gate, np.sin(2*np.pi*logarithmic)*gate
    if sid == "aud-noise-colour":
        hz = np.fft.rfftfreq(len(t), 1/RATE)
        spectrum = np.fft.rfft(rng.standard_normal(len(t)))
        # Match bandwidth. Filtering the same realization isolates the spectral tilt.
        spectrum[(hz < 40) | (hz > 10000)] = 0
        pink = np.fft.irfft(spectrum / np.sqrt(np.maximum(hz, 1)))
        white = np.fft.irfft(spectrum)
        return white*gate, pink*gate * (white.std() / pink.std())
    if sid == "aud-tone-colour":
        square = sum(_tone(t, 220*n) / n for n in range(1, 16, 2))
        return _tone(t, 220)*gate, square*gate
    if sid == "aud-hard-clip":
        clean = _tone(t, 250)
        return clean*gate, np.clip(clean, -.5, .5)*gate
    if sid == "aud-speed-pitch":
        pair = _tone(t, 220) * (_pulse(t, 0, .4) + _pulse(t, 1, 1.4))
        return pair, np.pad(pair[::2], (0, len(pair)//2))
    if sid in {"aud-reverse", "aud-echo-gap"}:
        attack = _tone(t, 310) + .4*_tone(t, 773) + .2*rng.standard_normal(len(t))
        if sid == "aud-reverse":
            hit = attack*np.exp(-2*t)*_pulse(t, 0, SECONDS, .005)
            return hit, hit[::-1]
        tap = attack*np.exp(-24*t)*_pulse(t, 0, .2, .005)

        def echoes(gap: int) -> Audio:
            return np.concatenate([tap[:gap] * .6**n for n in range(len(t)//gap)])

        return echoes(RATE//4), echoes(RATE//2)
    if sid == "aud-tremolo":
        note = _tone(t, 330)*gate
        return note*(.6 + .4*_tone(t, 2)), note*(.6 + .4*_tone(t, 5))
    if sid == "unsw-beats":
        note = _tone(t, 440)
        return (note + _tone(t, 442))*gate, (note + _tone(t, 445))*gate
    if sid == "aud-wah":
        def wah(rate: int) -> Audio:
            # Move a spectral peak across fixed partials without changing their pitches.
            center = 990 + 550*_tone(t, rate)
            sound = .2*_tone(t, 110)
            for hz in range(220, 1871, 110):
                sound += _tone(t, hz)*np.exp(-.5*((hz-center)/120)**2)
            return sound*gate

        return wah(1), wah(2)
    raise ValueError("unknown listening cue")


def _pair(sid: str) -> tuple[Audio, Audio]:
    if study := harmony_listening.STUDIES.get(sid):
        return (harmony_listening.synthesize(study.a, RATE, SECONDS),
                harmony_listening.synthesize(study.b, RATE, SECONDS))
    if sid in fl_vocal_listening.CUES:
        return fl_vocal_listening.synthesize(sid, False, RATE), fl_vocal_listening.synthesize(sid, True, RATE)
    if sid in fl_rhythm_listening.CUES:
        return fl_rhythm_listening.pair(sid, RATE)
    if sid in fl_mix_listening.CUES:
        return fl_mix_listening.pair(sid, RATE)
    if sid in fl_listening.CUES:
        return fl_listening.synthesize(sid, False, RATE), fl_listening.synthesize(sid, True, RATE)
    if sid.startswith("live-midi-"):
        tool = sid.removeprefix("live-midi-")
        return synthesize(tool, False, RATE), synthesize(tool, True, RATE)
    rng = np.random.default_rng(35)
    if not sid.startswith("ff-"):
        return _aural_pair(sid, rng)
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
        from scipy.signal import butter, sosfilt
        gate = _pulse(t, .18, .38)
        hiss = sosfilt(butter(4, 5000, btype="highpass", fs=RATE, output="sos"),
                       rng.standard_normal(len(t))) * gate
        voice = (_tone(t, 220) + .3 * _tone(t, 660)) * _pulse(t, 0, .62, .03)
        gain = 1 - .75 * gate
        return np.tile((voice + hiss) * gain, 4), np.tile(voice + hiss * gain, 4)
    return _reverb(sid, rng)


AudioPair = tuple[NDArray[np.float32], NDArray[np.float32]]
Timeline = list[list[int]]


def preview(sid: str, *, score: Contrast | None = None) -> tuple[AudioPair, tuple[Timeline | None, Timeline | None]]:
    guides: tuple[Timeline | None, Timeline | None] = (None, None)
    if sid not in LESSONS and not (sid in NINTH_CHAPTERS and score is not None):
        raise ValueError("unknown mix exercise")
    if sid == "lm-19-tone":
        score = OCTAVE
    if sid in arrangement.CUES:
        a = arrangement.stems(sid, False, RATE)
        b = arrangement.stems(sid, True, RATE)
        guides = arrangement.levels(a), arrangement.levels(b)
        first, second = a.sum(axis=0), b.sum(axis=0)
    elif score:
        first, second = score.a.audio(RATE, SECONDS), score.b.audio(RATE, SECONDS)
    else:
        first, second = _pair(sid)
    # One scale for the pair preserves the unchanged part of each exercise.
    gain = .49 / max(abs(first).max(), abs(second).max())
    return ((first * gain).astype(np.float32), (second * gain).astype(np.float32)), guides


def render(sid: str, *, score: Contrast | None = None) -> AudioPair:
    return preview(sid, score=score)[0]
