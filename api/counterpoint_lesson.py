"""Give the learner both mixes and the isolated lines, with a synchronized score."""
from base64 import b64encode
from io import BytesIO

import numpy as np
from numpy.typing import NDArray
from scipy.io import wavfile

from coach.counterpoint import EXAMPLES, RATE, SECONDS, Line, render
from .mix_coach import Advice, CoachClip, VoiceScore


_NAMES = ("Đô", "Đô♯", "Rê", "Rê♯", "Mi", "Fa", "Fa♯", "Sol", "Sol♯", "La", "La♯", "Si")


def labels(line: Line) -> list[str]:
    result = []
    for pitch in line:
        octave, name = divmod(abs(pitch), 12)
        note = f"{_NAMES[name]}{octave - 1}"
        result.append(("Ngân " if pitch < 0 else "") + note if pitch else "Nghỉ")
    return result


def illustrate_counterpoint(answer: Advice) -> None:
    if (answer.scope != "knowledge" or len(answer.sources) != 1 or answer.clips
            or answer.missing_inputs or answer.observations or answer.listen_window):
        return
    pair = EXAMPLES.get(answer.sources[0].id.partition(":")[0])
    if pair is None:
        return
    bass, a, b = map(render, (pair.base, pair.first, pair.second))
    muted = ["Tắt"] * len(pair.base)
    first, second, base = map(labels, (pair.first, pair.second, pair.base))

    def add(name: str, wave: NDArray[np.float32], melody: list[str], backing: list[str]) -> None:
        audio = BytesIO()
        wavfile.write(audio, RATE, wave)
        score = VoiceScore(melody=melody, base=backing, prompt=pair.prompt)
        answer.clips.append(CoachClip(name=name, wav=b64encode(audio.getvalue()).decode("ascii"), score=score))

    add("A · Hai bè", a + bass, first, base)
    add("B · Hai bè", b + bass, second, base)
    add("A · Giai điệu", a, first, muted)
    add("B · Giai điệu", b, second, muted)
    add("Bè nền", bass, muted, base)
    answer.demo_seconds = SECONDS
    answer.limitations.append("Hai bè tổng hợp trên máy, lấy Đô giữa là Đô4. Ví dụ ngắn chỉ minh họa cách đi bè và không chấm bản thu của bạn.")
