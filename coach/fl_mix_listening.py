"""Audible FL mixing principles using original signals, independent of the vendor DSP."""
import numpy as np
from numpy.typing import NDArray

Audio = NDArray[np.float64]
STEREO = {"fl-swap", "fl-pan", "fl-ping", "fl-room-width"}
CUES = {
    "fl-style-future-air": ("Khoảng lặng", "Lớp xào xạc",
        "Giữa mỗi cặp nốt ở B có một lớp nhiễu nhẹ mô phỏng tiếng giấy. Đếm số khoảng được lấp rồi nghe lại khi ẩn đáp án."),
    "fl-style-dnb": ("Giữ độ sáng", "Khép rồi mở",
        "Giai điệu chỉ có một nốt trầm. Nghe phần sáng dịu đi giữa B rồi trở lại. Thử ngân xem cao độ nền có đổi không."),
    "fl-polarity": ("Cộng cùng dấu", "Đảo dấu một lớp",
        "Hai lớp trầm giống nhau. B đảo dấu một lớp nên phần trầm triệt tiêu, tiếng gõ cao làm mốc vẫn còn."),
    "fl-swap": ("Thấp bên trái", "Thấp bên phải",
        "Nghe bằng tai nghe stereo. So tiếng thấp mở đầu và tiếng cao cuối câu. Tiếng giữa ở cùng vị trí trong cả hai mẫu."),
    "fl-pan": ("Tách hai bên", "Dồn sang trái",
        "Dùng tai nghe. A đặt hai nốt ở hai bên. B cộng hai bên sang trái ở mức giảm để bạn vẫn nghe được cả hai nốt."),
    "fl-duck": ("Bass giữ đều", "Bass nhường kick",
        "B giữ cú kick và hạ riêng bass ngay khi kick đánh. Nghe phần bass trở lại trong khoảng giữa hai cú."),
    "fl-knee": ("Chuyển gấp", "Chuyển mềm",
        "Sáu tiếng tăng dần mỗi lượt. Tập trung vào tiếng thứ ba và thứ tư quanh ngưỡng nén. B đưa tín hiệu vào nén từ từ hơn."),
    "fl-solo-band": ("Đủ ba vùng", "Nghe riêng vùng giữa",
        "A có ba nốt cùng vang. B lọc lấy vùng quanh 660 Hz. Hát theo nốt giữa rồi về A và tìm lại chính nốt đó."),
    "fl-eq-slope": ("Dốc 12 dB mỗi quãng tám", "Dốc 24 dB mỗi quãng tám",
        "Hai bộ lọc thông cao đều cắt ở 220 Hz. So nốt 110 Hz dưới điểm cắt với tiếng cao giữ nhịp."),
    "fl-eq-width": ("Giảm hẹp", "Giảm rộng",
        "Nghe chuỗi ba nốt lặp lại. Cả hai giảm tại 440 Hz. B giảm cả hai nốt bên cạnh nhiều hơn A."),
    "fl-room-low": ("Vang đủ dải", "Vang bớt trầm",
        "Tiếng gõ ban đầu giữ nguyên. Nghe phần ù trong khoảng sau mỗi cú. B bớt trầm riêng ở đuôi vang."),
    "fl-room-delay": ("Vang sau 15 ms", "Vang sau 100 ms",
        "Nghe tiếng gõ khô và tìm lúc phần vang bắt đầu. B cho đầu tiếng đứng riêng lâu hơn, giữ cùng đuôi vang."),
    "fl-room-width": ("Phòng ở giữa", "Phòng lan hai bên",
        "Dùng tai nghe stereo. Tiếng gõ ở giữa trong cả hai mẫu. Chỉ đuôi vang của B có thành phần khác nhau giữa hai tai."),
    "fl-ping": ("Vọng giữa", "Vọng đổi bên",
        "Dùng tai nghe stereo. Sau tiếng gốc ở giữa, bốn tiếng vọng của B lần lượt sang trái, phải, trái, phải."),
    "fl-echo-filter": ("Vọng giữ màu", "Vọng tối dần",
        "Hai mẫu có cùng tiếng gốc. Sau mỗi lần lặp, B giảm thêm phần cao. So tiếng dội đầu và cuối.")
}


def _edge(t: Audio) -> Audio:
    return np.clip(np.minimum(t, t[::-1]) / .006, 0., 1.)


def _tone(t: Audio, hz: float) -> Audio:
    return np.sin(2*np.pi*hz*t) * _edge(t)


def _stereo(sid: str, rate: int) -> tuple[Audio, Audio]:
    t = np.arange(rate//2) / rate
    low = _tone(t, 330)
    mid = _tone(t, 494)
    high = _tone(t, 740)
    off = np.zeros_like(t)
    left = np.concatenate([low, mid*.6, off])
    right = np.concatenate([off, mid*.6, high])
    base = np.tile(np.column_stack([left, right]), (2, 1))
    if sid == "fl-swap":
        return base, base[:, ::-1]
    merged = np.zeros_like(base)
    merged[:, 0] = base.mean(axis=1)
    return base, merged


def _echo(rate: int, stereo: bool) -> tuple[Audio, Audio]:
    t = np.arange(rate//4) / rate
    envelope = np.exp(-16*t)
    low, high = _tone(t, 440)*envelope, _tone(t, 3520)*envelope
    a = np.zeros((3*rate, 2) if stereo else 3*rate)
    b = np.zeros_like(a)
    for i in range(5):
        start = i*rate//2
        region = slice(start, start+len(t))
        level = .78**i
        hit = (low + .7*high) * level
        if stereo:
            a[region] = hit[:, None]
            if i:
                b[region, (i-1)%2] = np.sqrt(2)*hit
            else:
                b[region] = hit[:, None]
        else:
            a[region] = hit
            b[region] = (low + .7*high*(.45**i)) * level
    return a, b


def _room(sid: str, rate: int) -> tuple[Audio, Audio]:
    from scipy.signal import butter, sosfilt
    n = 3*rate//2
    direct = np.zeros(n)
    attack = np.arange(rate//14) / rate
    direct[:len(attack)] = _tone(attack, 660)*np.exp(-42*attack)
    t = np.arange(rate) / rate
    rng = np.random.default_rng(351)
    def field(low: int, resonance: float) -> Audio:
        noise = sosfilt(butter(2, [low, 2500], fs=rate, btype="bandpass", output="sos"),
                        rng.standard_normal(rate))
        return (.28*noise + resonance*np.sin(2*np.pi*132*t)) * _edge(t)*np.exp(-4*t)

    def place(tail: Audio, delay: int = 15) -> Audio:
        start = round(rate*delay/1000)
        result = np.zeros(n)
        result[start:start+len(tail)] = tail
        return result

    tail = field(70, .16)
    common = place(tail)
    if sid == "fl-room-width":
        side = place(field(600, 0.))
        a = np.column_stack([direct+common, direct+common])
        b = np.column_stack([direct+common+side, direct+common-side])
        return np.tile(a, (2, 1)), np.tile(b, (2, 1))
    other = place(tail, 100) if sid == "fl-room-delay" else place(
        sosfilt(butter(3, 420, fs=rate, btype="highpass", output="sos"), tail))
    return np.tile(direct+common, 2), np.tile(direct+other, 2)


def _knee(rate: int) -> tuple[Audio, Audio]:
    # Static gain computer, 4:1 compression, levels relative to the threshold.
    t = np.arange(rate//4) / rate
    note = _tone(t, 330)
    relative = np.array([-12., -7., -1., 1., 7., 12.])
    hard = relative - .75*np.maximum(relative, 0.)
    soft = np.where(abs(relative) < 12, relative - .75*(relative + 12)**2/48, hard)
    def play(levels: Audio) -> Audio:
        return np.tile(np.concatenate([note*10**(db/20) for db in levels]), 2)
    return play(hard), play(soft)


def pair(sid: str, rate: int) -> tuple[Audio, Audio]:
    if sid not in CUES:
        raise ValueError("unknown mixing comparison")
    if sid in {"fl-pan", "fl-swap"}:
        return _stereo(sid, rate)
    if sid in {"fl-ping", "fl-echo-filter"}:
        return _echo(rate, sid == "fl-ping")
    if sid.startswith("fl-room-"):
        return _room(sid, rate)
    if sid == "fl-knee":
        return _knee(rate)
    if sid == "fl-eq-width":
        from scipy.signal import iirpeak, lfilter
        t = np.arange(rate//2) / rate
        phrase = np.tile(np.concatenate([_tone(t, hz) for hz in (392, 440, 494)]), 2)
        def cut(q: float) -> Audio:
            return phrase - .8*lfilter(*iirpeak(440, q, fs=rate), phrase)
        return cut(24.), cut(2.)
    t = np.arange(3*rate) / rate
    pulse = t % .75
    envelope = np.exp(-10*pulse)
    tick = .34*_tone(t, 1320)*envelope
    bottom = .48*_tone(t, 110)
    if sid == "fl-style-future-air":
        note = _tone(t, 392) * np.maximum(0., np.sin(2*np.pi*pulse/.75))**2
        paper = np.random.default_rng(35).normal(size=len(t))
        gap = np.minimum(0., np.sin(2*np.pi*pulse/.75))**2
        return note, note + .065*gap*paper
    if sid == "fl-style-dnb":
        # Sweep the low-pass magnitude over partials of one sustained bass note.
        def filtered(cutoff: float | Audio) -> Audio:
            result = bottom.copy()
            for n in range(2, 15):
                hz = 110*n
                gain = 1/np.sqrt(1+(hz/cutoff)**4)
                result += (.55/n)*_tone(t, hz)*gain
            return result
        return filtered(1800.), filtered(170 + 1630*np.cos(np.pi*t/3)**2)
    if sid == "fl-polarity":
        return tick + 2*bottom, tick
    if sid == "fl-duck":
        kick = .68*_tone(t, 60)*envelope
        recovery = .22 + .78*np.clip((pulse-.065)/.31, 0., 1.)
        return kick+bottom, kick+bottom*recovery
    if sid == "fl-solo-band":
        from scipy.signal import butter, sosfilt
        chord = bottom + .38*_tone(t, 660) + .22*_tone(t, 2640)
        return chord, sosfilt(butter(3, [560, 790], fs=rate, btype="bandpass", output="sos"), chord)
    from scipy.signal import butter, sosfilt
    def highpass(order: int) -> Audio:
        return sosfilt(butter(order, 220, fs=rate, btype="highpass", output="sos"), tick+bottom)
    return highpass(2), highpass(4)
