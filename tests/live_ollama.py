"""Manual integration entry point in the installed project environment: python tests/live_ollama.py MODEL."""
import sys
from io import BytesIO

import numpy as np
import soundfile as sf

from coach.audio import analyze
from coach.tutor import LocalOllama, answers, lesson_for, measurements


def main(model: str) -> None:
    buf = BytesIO()
    rate = 16000
    tone = .2*np.sin(2*np.pi*440*np.arange(rate)/rate)
    sf.write(buf, tone, rate, format="WAV", subtype="PCM_16")
    report = analyze(buf.getvalue())
    lesson, facts, topics = lesson_for(report), measurements(report), answers(report)
    provider = LocalOllama()
    question = provider.choose(model, facts, lesson)
    assert question in lesson.questions
    topic = provider.route(model, "Loudness: integrated LUFS của bản này là bao nhiêu?", facts, list(topics))
    if topic != "Loudness":
        raise RuntimeError(f"Incorrect topic for the loudness question: {topic}")
    print(f"Model {model}: two inference requests passed; integrated loudness {report.lufs:.2f} LUFS.")


if __name__ == "__main__":
    main(sys.argv[1])
