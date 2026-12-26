"""A bounded notation lesson. No file access, no profile or learner audio."""
from dataclasses import dataclass
import re

import numpy as np

from .chord_search import MelodicLine, note_names
from .harmony_listening import sound
from .intent import fold
from .inversion import LETTERS, RATE, SECONDS, pitch_class

INTERVAL = "mt-intervalsintroduction"
ALTERED = "mt-augmentedanddiminishedintervals"
TRIAD = "mt-triadsintroduction"
_NUMBERS = ("một", "hai", "ba", "bốn", "năm", "sáu", "bảy")
_MAJOR = (0, 2, 4, 5, 7, 9, 11)
_CHORDS = {(3, 6): "giảm", (3, 7): "thứ", (4, 7): "trưởng", (4, 8): "tăng"}


@dataclass(frozen=True)
class Example:
    source: str
    names: tuple[str, ...]
    offsets: tuple[int, ...]
    label: str

    @property
    def key(self) -> str:
        direction = "d" if self.offsets[1] < 0 else "u"
        return "ref-pitch-" + direction + "-" + "-".join(self.names).lower().replace("#", "s")

    def render(self, together: bool) -> np.ndarray:
        """Same pitch and amplitude per voice for the two listening conditions."""
        t = np.arange(RATE * SECONDS) / RATE
        y = np.zeros_like(t)
        base = 60 + pitch_class(self.names[0])
        width = SECONDS if together else SECONDS / len(self.names)
        for i, step in enumerate(self.offsets):
            local = t if together else t - i * width
            envelope = np.clip(local / .02, 0, 1) * np.clip((width - 1/RATE - local) / .08, 0, 1)
            hz = 440 * 2 ** ((base + step - 69) / 12)
            y += .13 * envelope * np.sin(2 * np.pi * hz * local)
        return y.astype(np.float32)


def line_pair(line: MelodicLine, rate: int) -> tuple[np.ndarray, np.ndarray]:
    """Two three-second illustrations with identical timing, register and level."""
    full = (.15 * np.concatenate([sound((pitch,), rate, rate) for pitch in line.midi])).astype(np.float32)
    gap = full.copy()
    gap[rate:2*rate] = 0
    return gap, full


def _example(names: tuple[str, ...], down: bool) -> Example | None:
    if len(names) not in (2, 3):
        return None
    direction = -1 if down else 1
    root = names[0]
    degrees = tuple(direction * (LETTERS.index(n[0]) - LETTERS.index(root[0])) % 7 for n in names)
    spans = tuple(direction * (pitch_class(n) - pitch_class(root)) % 12 for n in names)
    if len(names) == 3:
        quality = _CHORDS.get((spans[1], spans[2]))
        if down or degrees != (0, 2, 4) or not quality:
            return None
        return Example(TRIAD, names, spans, root + " " + quality)
    degree, size = degrees[1], spans[1]
    if degree == 0 or size == 0:
        return None
    delta = size - _MAJOR[degree]
    qualities = ({-1: "giảm", 0: "đúng", 1: "tăng"} if degree in (3, 4)
                 else {-2: "giảm", -1: "thứ", 0: "trưởng", 1: "tăng"})
    if delta not in qualities:
        return None
    quality = qualities[delta]
    source = ALTERED if quality in ("tăng", "giảm") else INTERVAL
    return Example(source, names, (0, direction * size), "quãng " + _NUMBERS[degree] + " " + quality)


def read_example(text: str) -> Example | None:
    query = fold(text)
    if re.search(r"\b(?:quang tam|quang 8|octaves?|dao|chuyen giong|quang kep|ghep)\b", query):
        return None
    down = bool(re.search(r"\b(?:xuong|di xuong|descending)\b", query))
    if down and re.search(r"\b(?:len|ascending)\b", query):
        return None
    return _example(note_names(text), down)


def recall_pitch(key: str) -> Example | None:
    match = re.fullmatch(r"ref-pitch-([ud])-([a-g][sb]?(?:-[a-g][sb]?){1,2})", key)
    if not match:
        return None
    names = tuple(n[0].upper() + n[1:].replace("s", "#") for n in match[2].split("-"))
    example = _example(names, match[1] == "d")
    return example if example and example.key == key else None
