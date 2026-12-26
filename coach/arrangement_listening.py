"""Original four-bar arrangements. Derive the PC timeline from the rendered stems."""
import numpy as np
from numpy.typing import NDArray

Audio = NDArray[np.float64]
BARS = 4
BPM = 120
BEATS = 4
SECONDS = BARS * BEATS * 60 // BPM
TRACKS = ("Trống", "Bass", "Đàn")

CUES = {
    "fl-arrange-clone": ("Câu cao ở ô 2", "Câu cao ở ô 4",
        "Hát theo câu đàn đi xuống. A đặt câu này ở ô 2, B chuyển nó tới ô 4. Trống và bass giữ nguyên."),
    "fl-split-layers": ("Bass từ đầu", "Bass vào ô 3",
        "Gõ theo trống đều bốn ô. B để bass nghỉ hai ô đầu. Khi bass vào, bạn nghe phần nền thay đổi thế nào?"),
    "fl-mute-clip": ("Trống liên tục", "Trống nghỉ ô 3",
        "Đếm bốn phách của ô 3 dù trống nghỉ trong B. Câu đàn có còn giữ được mạch nhịp không?"),
    "fl-loop-return": ("Lặp từ đầu", "Bỏ qua ô dạo",
        "Ba ô đầu giống nhau. Ô 4 minh họa lúc quay vòng. A phát lại ô dạo, B trở về thẳng ô 2."),
    "fl-slice-fill": ("Đủ bốn phách", "Nghỉ một phách",
        "Trong B, cả ba lớp nghỉ ở phách cuối của ô 3 rồi cùng trở lại đầu ô 4. Vỗ tay vào khoảng trống đó."),
    "fl-stretch-clip": ("Câu dài một ô", "Câu dài hai ô",
        "Từ ô 2, nghe cùng bốn nốt trải trong một hoặc hai ô. Gõ theo trống để kiểm tra tốc độ nền không đổi."),
    "fl-crossfade": ("Đổi ngay", "Chồng một phách",
        "Để ý chỗ nối giữa ô 2 và 3. B cho bass và đàn cùng vang trong nửa giây, một bè nhỏ dần khi bè kia lớn dần."),
    "fl-hold": ("Lên dần", "Giữ rồi nhảy",
        "Từ ô 2, A nâng dần mức đàn. B giữ đàn nhỏ đến đầu ô 3. Nghe lại ô 3 để so mức đích."),
}


def _note(rate: int, length: int, midi: int) -> Audio:
    t = np.arange(length) / rate
    phase = 2*np.pi * 440 * 2**((midi-69)/12) * t
    ramp = np.clip(np.minimum(t, t[::-1]) / .012, 0., 1.)
    return (.85*np.sin(phase) + .15*np.sin(2*phase)) * ramp


def _drum(rate: int, beat: int) -> Audio:
    t = np.arange(beat) / rate
    kick = np.sin(2*np.pi*(53*t + 2.8*(1-np.exp(-44*t)))) * np.exp(-19*t)
    tick = np.sin(2*np.pi*2200*t) * np.exp(-85*t)
    # End the decay inside the eighth note so a quiet residual isn't
    # mistaken for a sounding step after rounding the timeline to percent.
    return (.74*kick + .26*tick) * np.clip(t/.002, 0., 1.) * np.clip((.25-t)/.02, 0., 1.)


def stems(sid: str, changed: bool, rate: int) -> Audio:
    """Render a 120 BPM reference and its variation, preserving the sample grid."""
    if sid not in CUES or rate % 8:
        raise ValueError("unsupported arrangement or sample rate")
    beat = rate * 60 // BPM
    bar = BEATS * beat
    parts = np.zeros((len(TRACKS), BARS * bar))
    drums, bass, keys = parts
    drums[:] = np.tile(_drum(rate, beat), BEATS * BARS)
    low = .44*_note(rate, int(.85*beat), 45)
    for start in range(0, len(bass), beat):
        bass[start:start+len(low)] = low
    for i in range(BARS):
        descending = sid == "fl-arrange-clone" and i == (3 if changed else 1)
        pitches = (76, 72, 69, 64) if descending else (60, 64, 67, 69)
        for j, midi in enumerate(pitches):
            start = i*bar + j*beat
            note = _note(rate, int(.7*beat), midi)
            keys[start:start+len(note)] = .32*note

    if sid == "fl-split-layers" and changed:
        bass[:2*bar] = 0
    elif sid == "fl-mute-clip" and changed:
        drums[2*bar:3*bar] = 0
    elif sid == "fl-loop-return":
        bass[:bar] = keys[:bar] = 0
        source = bar if changed else 0
        parts[:, 3*bar:] = parts[:, source:source+bar]
    elif sid == "fl-slice-fill" and changed:
        parts[:, 3*bar-beat:3*bar] = 0
    elif sid == "fl-stretch-clip":
        keys[:] = 0
        interval = 2*beat if changed else beat
        for i, midi in enumerate((60, 64, 67, 69)):
            start = bar + i*interval
            note = _note(rate, int(.8*interval), midi)
            keys[start:start+len(note)] = .32*note
    elif sid == "fl-crossfade":
        span = beat if changed else round(.016*rate)
        x = np.clip((np.arange(len(keys)) - 2*bar)/span + .5, 0., 1.) * np.pi/2
        bass[:] = .43*_note(rate, len(keys), 45)*np.where(x < np.pi/2, np.cos(x), 0.)
        keys[:] = .43*_note(rate, len(keys), 64)*np.sin(x)
    elif sid == "fl-hold":
        keys[:bar] *= .15
        keys[bar:2*bar] *= .15 if changed else np.linspace(.15, 1., bar)
    return parts


def levels(parts: Audio) -> list[list[int]]:
    """Peak per sixteenth, relative to the loudest peak in the same layer."""
    cells = np.max(np.abs(parts.reshape(len(TRACKS), BARS*BEATS*4, -1)), axis=2)
    reference = np.maximum(cells.max(axis=1, keepdims=True), 1e-12)
    return np.rint(100*cells/reference).astype(int).tolist()
