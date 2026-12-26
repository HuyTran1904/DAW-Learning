"""Paired, original rhythm exercises. All positions are one-based."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

RATE = 24_000
SECONDS = 3


@dataclass(frozen=True)
class Pattern:
    name: str
    hits: tuple[int, ...]


@dataclass(frozen=True)
class Pair:
    steps: int
    every: int
    versions: tuple[Pattern, Pattern]
    prompt: str
    chord: bool = False


EXAMPLES = {
    "mtlab-clave": Pair(16, 2, (
        Pattern("Son clave 3–2", (1, 4, 7, 11, 13)),
        Pattern("Son clave 2–3", (3, 5, 9, 12, 15)),
    ), "Bật lặp. Mỗi ô nhịp có bốn tiếng trầm. Đếm tiếng sáng trước và sau bước 9, rồi đổi chiều."),
    "mtlab-offbeat": Pair(8, 2, (
        Pattern("Sau phách đầu", (3, 5, 7)),
        Pattern("Giữa các phách", (2, 4, 6, 8)),
    ), "Gõ chân theo bốn tiếng trầm. Các hợp âm đến cùng chân hay xen giữa hai lần gõ?", True),
    # LCM(8, 3) permits exact subdivisions of both patterns, no rounding.
    "omt-three-two": Pair(24, 3, (
        Pattern("Nhóm 3 + 3 + 2", (1, 10, 19)),
        Pattern("Liên ba đều", (1, 9, 17)),
    ), "Bật lặp và đếm tám tiếng trầm mỗi vòng. Nghe từ tiếng sáng cuối tới đầu vòng. "
       "Với 3 + 3 + 2, khoảng cuối ngắn hơn. Mỗi tiếng trầm cách nhau ba bước nhỏ trên lưới."),
    "mt-meter": Pair(12, 1, (
        Pattern("3/4 · Ba nhóm đôi", (1, 3, 5, 7, 9, 11)),
        Pattern("6/8 · Hai nhóm ba", (1, 4, 7, 10)),
    ), "Gõ theo tiếng trầm. Cứ sáu tiếng, bạn nghe thấy ba hay hai điểm nhấn? Mỗi lượt gồm hai ô nhịp."),
    "lm-praxis": Pair(12, 4, (
        Pattern("Nhấn mỗi 4 bước", (1, 5, 9)),
        Pattern("Nhấn mỗi 3 bước", (1, 4, 7, 10)),
    ), "Bật lặp đoạn. Đếm ba tiếng trầm mỗi vòng và nghe khi nào điểm nhấn lại trùng tiếng trầm."),
    "lm-single-ladies": Pair(16, 2, (
        Pattern("Trên phách ba", (9,)), Pattern("Sau nửa phách", (11,)),
    ), "Cứ hai tiếng trầm là một phách. So tiếng sáng ở bước 9 với bước 11."),
    "lm-backbeats": Pair(16, 4, (
        Pattern("Phách 1 và 3", (1, 9)), Pattern("Phách 2 và 4", (5, 13)),
    ), "Đếm bốn tiếng trầm. Đổi lượt để nghe điểm nhấn chuyển sang phách hai và bốn."),
    "lm-get-up-stand-up": Pair(16, 4, (
        Pattern("Ngay phách", (1, 5, 9, 13)), Pattern("Giữa hai phách", (3, 7, 11, 15)),
    ), "Gõ chân theo tiếng trầm. Đổi lượt và nghe xem hợp âm vang cùng chân hay khi chân nhấc lên.", True),
    "lm-make-beats": Pair(16, 8, (
        Pattern("Chỉ trống trầm", ()), Pattern("Thêm bước 5", (5,)),
    ), "Nghe hai tiếng trầm, rồi thêm một tiếng sáng vào đúng khoảng giữa chúng."),
}


def render(pair: Pair, pattern: Pattern) -> NDArray[np.float32]:
    """Use integer sample boundaries, fixed gain and smooth, short envelopes."""
    frames = RATE * SECONDS // pair.steps
    bars = np.zeros((pair.steps, frames), dtype=np.float32)
    # Keep a silent tail before the next subdivision on denser grids.
    length = min(RATE * 14 // 100, frames - RATE // 100)
    t = np.arange(length, dtype=np.float64) / RATE
    envelope = np.sin(np.pi * t / (length / RATE)) ** 2 * np.exp(-16 * t)
    drum = np.sin(2 * np.pi * (126 * t - 125 * t**2))
    tones = (523.251, 659.255, 783.991) if pair.chord else (880., 1320.)
    bright = sum(np.sin(2 * np.pi * hz * t) for hz in tones) / len(tones)
    bars[::pair.every, :len(t)] = .95 * drum * envelope
    for hit in pattern.hits:
        bars[hit - 1, :len(t)] += .85 * bright * envelope
    return bars.ravel()
