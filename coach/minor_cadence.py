"""Paired v–i and V–i examples in 12-tone equal temperament, never inferred from audio."""
from dataclasses import dataclass

import numpy as np

from .inversion import LETTERS, RATE, pitch_class

SOURCE = "mt-diatonicchordsinminor"
SECONDS = 3


@dataclass(frozen=True)
class MinorCadence:
    key: str

    @property
    def topic(self) -> str:
        return "ref-minor-" + self.key.lower().replace("#", "s")

    def spell(self, degree: int, offset: int) -> str:
        letter = LETTERS[(LETTERS.index(self.key[0]) + degree - 1) % 7]
        difference = (pitch_class(self.key) + offset - pitch_class(letter) + 6) % 12 - 6
        return letter + ("#" if difference > 0 else "b") * abs(difference)

    @property
    def dominant(self) -> str:
        return self.spell(5, 7)

    def render(self, raised: bool) -> np.ndarray:
        # Both examples share the same timing, gain and final chord.
        t = np.arange(RATE * SECONDS // 2) / RATE
        envelope = np.minimum(1, np.minimum(t / .02, (t[-1] - t) / .09))
        tonic = 60 + pitch_class(self.key)

        def chord(intervals: tuple[int, int, int]) -> np.ndarray:
            frequencies = 440 * 2 ** ((tonic + np.asarray(intervals) - 69) / 12)
            voices = np.sin(2 * np.pi * frequencies[:, None] * t)
            return .11 * envelope * voices.sum(axis=0)

        return np.concatenate((chord((-5, -1 if raised else -2, 2)), chord((0, 3, 7)))).astype(np.float32)
