"""Opt-in local integration check with a one-second, generated reference."""
from io import BytesIO

import numpy as np
import soundfile as sf

from .audio import analyze
from .tutor import LocalOllama, QuestionProvider, answers, lesson_for, measurements


def probe_model(model: str, provider: QuestionProvider | None = None) -> float:
    buf = BytesIO()
    rate = 16000
    tone = .2 * np.sin(2 * np.pi * 440 * np.arange(rate) / rate)
    sf.write(buf, tone, rate, format="WAV", subtype="PCM_16")
    report = analyze(buf.getvalue())
    lesson, facts, topics = lesson_for(report), measurements(report), answers(report)
    local = provider or LocalOllama()
    if local.choose(model, facts, lesson) not in lesson.questions:
        raise ValueError("Câu hỏi trả về nằm ngoài danh sách đã chuẩn bị.")
    topic = local.route(model, "Loudness: integrated LUFS của bản này là bao nhiêu?", facts, list(topics))
    if topic != "Loudness" or report.lufs is None:
        raise ValueError("Mô hình chưa chọn đúng chủ đề Loudness. Dùng giải thích offline để đối chiếu.")
    return report.lufs
