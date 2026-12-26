"""Attach a listening check only to the corresponding verified lesson."""
from base64 import b64encode
from io import BytesIO

from scipy.io import wavfile

from coach.knowledge import phrases
from coach.rhythm_example import EXAMPLES, RATE, SECONDS, render
from .mix_coach import Advice, CoachClip, RhythmGrid


def illustrate_rhythm(answer: Advice, question: str) -> None:
    if (answer.scope != "knowledge" or len(answer.sources) != 1 or answer.clips
            or answer.missing_inputs or answer.observations or answer.listen_window):
        return
    sid = answer.sources[0].id.partition(":")[0]
    # A bare choice of meters could ask about a recording. Offer the pair
    # only for a listening exercise, an explicit comparison, or its recall.
    if sid == "mt-meter" and not phrases(question) & {
        "phan biet", "so sanh", "nghe", "dem", "go", "vi du", "khac nhau", "on kien thuc",
    }:
        return
    pair = EXAMPLES.get(sid)
    if pair is None:
        return
    for pattern in pair.versions:
        audio = BytesIO()
        wavfile.write(audio, RATE, render(pair, pattern))
        answer.clips.append(CoachClip(
            name=pattern.name, wav=b64encode(audio.getvalue()).decode("ascii"),
            grid=RhythmGrid(steps=pair.steps, every=pair.every,
                            accents=list(pattern.hits), prompt=pair.prompt)))
    answer.demo_seconds = SECONDS
    answer.limitations.append("Âm tổng hợp trên máy để so vị trí nhấn. Bài tập giữ lưới đều và không đo bản thu của bạn.")
