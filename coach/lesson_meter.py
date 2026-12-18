"""Measure the exact PCM excerpts distributed with a mastering lesson."""
from dataclasses import dataclass
from io import BytesIO
import wave

from .acoustics import db
from .audio import analyze
from .grading import master_metrics


@dataclass(frozen=True)
class LessonExcerpt:
    label: str
    wav: bytes
    lufs: float | None
    rms_dbfs: float | None
    peak_dbfs: float | None
    interpolated_dbfs: float | None
    crest_db: float | None


def measure_lesson_pair(demo: bytes) -> list[LessonExcerpt]:
    """Split a 2 s + 250 ms gap + 2 s lesson without normalizing or re-quantizing."""
    excerpts = []
    with wave.open(BytesIO(demo), "rb") as source:
        rate = source.getframerate()
        length = 2 * rate
        if source.getnframes() != 2 * length + rate // 4:
            raise ValueError("Mẫu bài học cần hai đoạn 2 giây cách nhau 250 ms.")
        for label, start in (("A", 0), ("B", length + rate // 4)):
            source.setpos(start)
            frames = source.readframes(length)
            if len(frames) != length * source.getnchannels() * source.getsampwidth():
                raise ValueError("Thiếu dữ liệu trong đoạn mẫu.")
            stream = BytesIO()
            with wave.open(stream, "wb") as target:
                target.setparams(source.getparams()._replace(nframes=length))
                target.writeframes(frames)
            wav = stream.getvalue()
            report = analyze(wav)
            metrics = master_metrics(report)
            excerpts.append(LessonExcerpt(label, wav, report.lufs, db(report.rms), db(report.peak),
                                          metrics["peak_4x_dbfs"], metrics["crest_db"]))
    return excerpts
