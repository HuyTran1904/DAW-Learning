"""Two written frequencies for a short beat demonstration, with no file access."""
from dataclasses import dataclass
import re

import numpy as np
from numpy.typing import NDArray

from .intent import fold

SOURCE = "unsw-beats"
RATE = 24000
SECONDS = 4
_HZ = r"(\d{2,4}(?:[.,]\d)?)"
_PAIR = re.compile(rf"(?<![\w.,+-]){_HZ}\s*(?:hz\s*)?(?:\bva\b|\bvoi\b|\+)\s*{_HZ}\s*hz\b")
_SOUND = re.compile(r"\b(?:(?:hai|2) (?:am|tan so|not|song|day)|song sin|sine waves?|am sin|(?:am|not) (?=\d)|phach giao thoa)\b")
_INTERACTION = re.compile(
    r"\b(?:(?:bat|phat|nghe|danh|keu) (?:chung|cung|dong thoi)|cung luc|chong len nhau|dong thoi|"
    r"phach|phong|giao thoa|nhip dap|gan nhau|luc to|luc manh|beats?)\b"
)
_OTHER = re.compile(
    r"\b(?:file|tep|wav|ban thu|ban mix|doan nay|bai toi|thu am|do pho|bpm|giay|"
    r"eq|filter|bo loc|sample rate|lay mau|quet|sweep|khz|phuong trinh)\b"
)


@dataclass(frozen=True)
class BeatPair:
    # Integers in tenths of Hz keep the history key unambiguous and locale independent.
    low: int
    high: int

    def __post_init__(self) -> None:
        if not (800 <= self.low < self.high <= 16000 and 5 <= self.high - self.low <= 100):
            raise ValueError("outside listening demo range")

    @property
    def key(self) -> str:
        return f"ref-beats-{self.low}-{self.high}"

    def render(self) -> tuple[NDArray[np.float32], NDArray[np.float32]]:
        t = np.arange(SECONDS * RATE) / RATE
        fade = np.minimum(1., np.minimum(t, t[::-1]) / .015)
        first = np.sin(2*np.pi*(self.low / 10)*t)
        second = np.sin(2*np.pi*(self.high / 10)*t)
        # The pair has the same nominal RMS as the solo. Do not normalize the
        # envelope, which would remove the cue the learner is listening for.
        return ((.24 * first * fade).astype(np.float32),
                (.24 / np.sqrt(2) * (first + second) * fade).astype(np.float32))


def read_pair(text: str) -> BeatPair | None:
    q = fold(text.replace("−", "-").replace("–", "-").replace("—", "-"))
    if _OTHER.search(re.sub(r"\bmoi giay\b", "", q)) or not _SOUND.search(q):
        return None
    match = _PAIR.search(q)
    if not match:
        return None
    if not _INTERACTION.search(q):
        # Accept a bare description of two tones. Other instructions (e.g.
        # asking about intervals or tuning) should keep their own intent.
        if not re.fullmatch(r"\s*(?:hai|2) (?:am|not|song sin)\s+", q[:match.start()]) or q[match.end():].strip(" .!?"):
            return None
    rest = re.sub(r"\b2 (?=am\b|tan so\b|not\b|song\b|day\b)", "hai ", q[:match.start()] + " " + q[match.end():])
    if re.search(r"\d|[-+]\s*$", rest) or q[:match.start()].rstrip().endswith(("-", "+")):
        return None
    low, high = sorted(round(10 * float(s.replace(",", "."))) for s in match.groups())
    try:
        return BeatPair(low, high)
    except ValueError:
        return None


def recall_pair(topic: str) -> BeatPair | None:
    match = re.fullmatch(r"ref-beats-([1-9]\d{2,4})-([1-9]\d{2,4})", topic)
    if match:
        try:
            return BeatPair(int(match[1]), int(match[2]))
        except ValueError:
            pass
    return None
