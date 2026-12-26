"""Local equal divisions and written chords. The score is the only audio input."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .chord_search import ChordExample, Ninth
from .harmony_listening import sound


@dataclass(frozen=True)
class Sequence:
    name: str
    labels: tuple[str, ...]
    notes: tuple[tuple[float, ...], ...]

    def audio(self, rate: int, seconds: int) -> NDArray[np.float64]:
        length = rate * seconds
        steps = len(self.labels)
        if steps != len(self.notes) or not steps:
            raise ValueError("score must have one label per step")
        # Compute each boundary independently. 13 equal steps do not divide
        # 72,000 frames, and repeated rounding would drift from the cursor.
        return np.concatenate([
            sound(keys, (i+1)*length//steps - i*length//steps, rate)
            for i, keys in enumerate(self.notes)
        ])


@dataclass(frozen=True)
class Contrast:
    a: Sequence
    b: Sequence
    prompt: str


def equal_division(count: int) -> Sequence:
    """One octave from A3 to A4, including both endpoints."""
    return Sequence(f"{count} bậc đều", tuple(str(n) for n in range(count+1)),
                    tuple((57 + 12*n/count,) for n in range(count+1)))


OCTAVE = Contrast(
    equal_division(12), equal_division(19),
    "Từ 220 đến 440 Hz trong ba giây. Số trên ô là số bước tính từ nốt đầu. "
    "Ở B mỗi bước nhỏ hơn và các nốt đến nhanh hơn. Nghe chậm rồi so hai nốt đầu ở mỗi lượt.",
)


def chord_contrast(chord: ChordExample) -> Contrast:
    """Hear the changing voice alone, then against the same supporting notes."""
    root = chord.root
    common = tuple(root + offset for offset in chord.common)
    if chord.adds_seventh:
        # The seventh is heard first, then muted in A and present in B.
        cue = ((root + 21,), (root + chord.offset,))
        names = (chord.before, chord.after)
        return Contrast(
            Sequence(chord.first, (*names, chord.first), (*cue, common)),
            Sequence(chord.second, (*names, chord.second), (*cue, (*common, root + chord.offset))),
            f"Hai ô đầu giống nhau. Nghe nốt {chord.after} ở ô 2 rồi tìm lại nó trong hợp âm cuối của B. "
            f"Nốt {chord.before} vẫn ở trên cùng trong cả hai mẫu.",
        )
    first = root + chord.offset
    second = first + chord.change
    cue = (first,)
    return Contrast(
        Sequence(chord.first, (chord.before, chord.before, chord.first), (cue, cue, (*common, first))),
        Sequence(chord.second, (chord.before, chord.after, chord.second), (cue, (second,), (*common, second))),
        f"Trong mẫu B, hát {chord.before} đến {chord.after} ở hai ô đầu. "
        "Tua đến ô 3 để so hai hợp âm. Các nốt khác giữ nguyên.",
    )

def ninth_contrast(chord: Ninth) -> Contrast:
    """Shared ninth and seventh cues, followed by the chord without/with the ninth."""
    labels = chord.notes[-1], chord.notes[-2]
    cue = ((chord.midi[-1],), (chord.midi[-2],))
    seventh = chord.name[:-1] + "7"
    return Contrast(
        Sequence(seventh, (*labels, seventh), (*cue, chord.midi[:-1])),
        Sequence(chord.name, (*labels, chord.name), (*cue, chord.midi)),
        f"Ô đầu phát nốt chín {labels[0]}, ô thứ hai phát nốt bảy {labels[1]}. "
        f"So ô cuối của {seventh} với {chord.name}. Bạn có nghe lại nốt ở ô đầu không?",
    )
