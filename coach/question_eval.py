"""Reviewer-labelled, single-intent Analyzer routing checks, isolated from learner data."""
import csv
from dataclasses import dataclass
from io import StringIO

from .analyzer_questions import TERMS, resolve
from .audio import analyze
from .lesson_audio import lesson_demo
from .lesson_search import normalize
from .tutor import QuestionProvider, measurements


LABELS = {
    "peak": "Peak và clipping", "lufs": "Loudness", "bands": "Phân bố phổ",
    "exercise": "Bài tập và kiểm chứng", "limits": "Giới hạn phép đo",
    "rms": "Mức RMS", "true_peak": "Đỉnh nội suy", "mono": "Gộp mono",
    "outside": None,
}
HEADER = "question,topic\r\n"


@dataclass(frozen=True)
class Case:
    line: int
    question: str
    expected: str | None


def parse_cases(data: bytes) -> list[Case]:
    if len(data) > 64 * 1024:
        raise ValueError("CSV vượt giới hạn 64 KiB.")
    cases: list[Case] = []
    seen: set[str] = set()
    try:
        reader = csv.reader(StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        if next(reader, None) != ["question", "topic"]:
            raise ValueError("Dòng đầu cần đúng hai cột question,topic.")
        for row in reader:
            if not row:
                continue
            if len(row) != 2:
                raise ValueError(f"Dòng {reader.line_num} cần hai cột.")
            question, label = (item.strip() for item in row)
            key = normalize(question)
            if not key or len(question) > 500 or "\x00" in question or label not in LABELS:
                raise ValueError(f"Dòng {reader.line_num} cần câu hỏi tối đa 500 ký tự và mã hợp lệ.")
            if key in seen:
                raise ValueError(f"Dòng {reader.line_num} trùng câu hỏi sau khi chuẩn hóa.")
            seen.add(key)
            cases.append(Case(reader.line_num, question, LABELS[label]))
            if len(cases) > 100:
                raise ValueError("Mỗi CSV nhận tối đa 100 câu.")
    except (UnicodeDecodeError, csv.Error) as exc:
        raise ValueError("Kiểm tra UTF-8 và dấu ngoặc kép trong CSV.") from exc
    if not cases:
        raise ValueError("Chưa có câu hỏi.")
    return cases


@dataclass(frozen=True)
class Score:
    line: int
    expected: str | None
    predicted: tuple[str, ...]

    @property
    def correct(self) -> bool:
        return self.predicted == ((self.expected,) if self.expected else ())


def offline(cases: list[Case]) -> list[Score]:
    return [Score(c.line, c.expected, resolve(c.question).topics) for c in cases]


def raw_model(cases: list[Case], provider: QuestionProvider, model: str) -> list[Score]:
    if len(cases) > 20:
        raise ValueError("Mỗi lần thử Ollama nhận tối đa 20 câu.")
    facts = measurements(analyze(lesson_demo("gain")))
    results = []
    for case in cases:
        topic = provider.route(model, case.question, facts, list(TERMS))
        results.append(Score(case.line, case.expected, (topic,) if topic else ()))
    return results


def counts(rows: list[Score]) -> dict[str, int]:
    return {
        "total": len(rows),
        "correct": sum(r.correct for r in rows),
        "outside": sum(r.expected is None for r in rows),
        "false_accept": sum(r.expected is None and not r.correct for r in rows),
        "false_reject": sum(r.expected is not None and not r.predicted for r in rows),
        "wrong_topics": sum(r.expected is not None and bool(r.predicted) and not r.correct for r in rows),
    }
