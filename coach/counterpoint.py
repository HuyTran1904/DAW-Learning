"""Render the two original parts in each PC exercise on a shared sample clock."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

RATE = 12000
SECONDS = 3
# MIDI pitches. A zero is a rest, a negative pitch continues the preceding note.
Line = tuple[int, ...]


@dataclass(frozen=True)
class Example:
    base: Line
    first: Line
    second: Line
    prompt: str


EXAMPLES = {
    "omt-voices": Example((60, 62, 64), (67, 65, 67), (67, 53, 67),
        "Hát theo bè giai điệu. Tại cột 2, nghe xem ở bản nào giai điệu đi xuống dưới bè nền."),
    "omt-weak": Example((48, -48, 52, -52), (64, 65, 67, -67), (64, 0, 67, -67),
        "Gõ phách 1 và 3 mỗi ô. Khi bỏ Fa ở cột 2, đường đi từ Mi đến Sol thay đổi thế nào?"),
    "omt-four": Example((48, -48, -48, -48), (64, 65, 67, 69), (64, 67, 64, 69),
        "Đếm bốn phách. So phách 2 ở hai bản rồi nghe riêng giai điệu. Trở lại cả hai bè để nghe nốt đó trên Đô."),
    "omt-sync": Example((53, -53, 55, -55), (0, 60, -60, 59), (0, 60, 60, 59),
        "Mỗi cột dài hai phách. Nghe từ cột 2 qua đầu ô mới ở cột 3. Bản nào đánh lại Đô cùng lúc bè nền đổi nốt?"),
}


def render(line: Line) -> NDArray[np.float32]:
    """A tie extends the same oscillator and envelope, without a new attack."""
    samples = RATE * SECONDS
    if not line:
        raise ValueError("A part must contain notes")
    width, remainder = divmod(samples, len(line))
    if remainder or line[0] < 0:
        raise ValueError("Invalid grid or leading tie")
    wave = np.zeros(samples, dtype=np.float32)
    fade = np.sin(np.linspace(0, np.pi / 2, RATE // 80)) ** 2
    for index, pitch in enumerate(line):
        if pitch < 0:
            if abs(line[index - 1]) != -pitch:
                raise ValueError("A tie must keep the same pitch")
            continue
        if not pitch:
            continue
        end = index + 1
        while end < len(line) and line[end] == -pitch:
            end += 1
        time = np.arange(width * (end - index)) / RATE
        phase = 2 * np.pi * 440 * 2**((pitch - 69) / 12) * time
        sound = (.16 * np.sin(phase) + .025 * np.sin(2 * phase)) * (.85 + .15 * np.exp(-6 * time))
        sound[:len(fade)] *= fade
        sound[-len(fade):] *= fade[::-1]
        wave[index * width:end * width] = sound
    return wave
