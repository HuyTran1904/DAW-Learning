"""Audible examples from written major/minor slash chords only."""
from dataclasses import dataclass
import re

import numpy as np

from .chord_search import _NOTES, _ALTER, _SYMBOL

RATE = 24000
SECONDS = 2
LETTERS = "CDEFGAB"


def pitch_class(note: str) -> int:
    return (_NOTES[note[0]] + _ALTER[note[1:]]) % 12


@dataclass(frozen=True)
class Inversion:
    root: str
    minor: bool
    bass: str

    @property
    def triad(self) -> str:
        return self.root + ("m" if self.minor else "")

    @property
    def symbol(self) -> str:
        return self.triad + "/" + self.bass

    @property
    def intervals(self) -> tuple[int, int, int]:
        return (0, 3 if self.minor else 4, 7)

    def describe(self) -> str:
        steps = (LETTERS.index(self.bass[0]) - LETTERS.index(self.root[0])) % 7
        distance = (pitch_class(self.bass) - pitch_class(self.root)) % 12
        if distance not in self.intervals:
            role = "nốt bass nằm ngoài hợp âm ba, chưa thể gọi là thế đảo"
        elif steps != 2 * self.intervals.index(distance):
            role = "cần kiểm tra cách viết nốt đồng âm trước khi gọi thế đảo"
        else:
            role = ("thế gốc", "đảo một vì bass là âm ba", "đảo hai vì bass là âm năm")[steps // 2]
        return f"{self.symbol} đặt {self.bass} ở dưới cùng, {role}."

    def render(self) -> np.ndarray:
        """Hear the bass alone, then add an unchanged upper triad in 12-TET."""
        t = np.arange(SECONDS * RATE) / RATE

        def tone(midi: int, start: float) -> np.ndarray:
            hz = 440 * 2 ** ((midi - 69) / 12)
            rise = np.clip((t - start) / .025, 0, 1)
            fall = np.clip((t[-1] - t) / .12, 0, 1)
            return .115 * rise * fall * np.sin(2 * np.pi * hz * (t - start))

        y = tone(48 + pitch_class(self.bass), 0)
        for interval in self.intervals:
            y += tone(60 + pitch_class(self.root) + interval, .65)
        return y.astype(np.float32)


def examples(text: str) -> list[Inversion]:
    matches = list(_SYMBOL.finditer(text.replace("♯", "#").replace("♭", "b")))
    chords = []
    if any(m[0]=="A/B" for m in matches) and not re.search(r"(?i)hợp âm|hop am|chord|thế đảo|the dao|bass", text):
        return []
    for m in matches:
        if not m[4]:
            continue
        if m[3] not in (None, "m"):
            return []
        chord = Inversion(m[1] + m[2], bool(m[3]), m[4] + m[5])
        if chord not in chords:
            chords.append(chord)
    if not 1 <= len(chords) <= 2 or len({c.triad for c in chords}) != 1:
        return []
    first = chords[0]
    return [Inversion(first.root, first.minor, first.root),
            *(c for c in chords if c.bass != first.root)]


def example_key(chords: list[Inversion]) -> str:
    return "ref-bass-" + "-".join(c.symbol.lower().replace("#","s").replace("/","z") for c in chords[1:])


def recall_examples(key: str) -> list[Inversion]:
    """Decode only a bounded notation key, never the original free-form question."""
    names = []
    for token in key.removeprefix("ref-bass-").split("-"):
        match = re.fullmatch("([a-g])([sb]?m?)z([a-g])([sb]?)", token)
        if not match:
            return []
        name = match[1].upper() + match[2] + "/" + match[3].upper() + match[4]
        names.append(name.replace("s","#"))
    chords = examples(" ".join(names))
    return chords if len(chords)>1 and example_key(chords)==key else []
