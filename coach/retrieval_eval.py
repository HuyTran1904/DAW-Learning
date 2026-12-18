"""Evaluate the live local retriever against reviewer-supplied section labels."""
import csv
from dataclasses import dataclass
from io import StringIO
import sqlite3

from .grading_library import CATALOG, fingerprint, retrieve


def blank_template() -> bytes:
    return "question,source_id,section\r\n".encode("utf-8-sig")


def source_catalog(conn: sqlite3.Connection) -> bytes:
    text = StringIO(newline="")
    writer = csv.writer(text)
    writer.writerow(("source_id", "section"))
    writer.writerows(conn.execute("SELECT id,section FROM grade_sources ORDER BY id,section"))
    return text.getvalue().encode("utf-8-sig")


@dataclass(frozen=True)
class Result:
    query: str
    expected: tuple[tuple[str, str], ...]
    returned: tuple[tuple[str, str], ...]

    @property
    def rank(self) -> int | None:
        return next((i for i, hit in enumerate(self.returned, 1) if hit in self.expected), None)


def summary(results: list[Result]) -> dict:
    """Export counts without learner questions or their associated labels."""
    known = [item for item in results if item.expected]
    outside = [item for item in results if not item.expected]
    return {
        "format": "retrieval-eval/1", "index": fingerprint(CATALOG),
        "known": len(known), "top1": sum(item.rank == 1 for item in known),
        "top3": sum(item.rank is not None for item in known),
        "outside": len(outside), "correctly_empty": sum(not item.returned for item in outside),
        "missed": sum(item.rank is None for item in known),
        "unexpected_results": sum(bool(item.returned) for item in outside),
    }


def evaluate(conn: sqlite3.Connection, data: bytes) -> list[Result]:
    if len(data) > 128 * 1024:
        raise ValueError("CSV vượt giới hạn 128 KiB.")
    try:
        rows = csv.reader(StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        if next(rows, None) != ["question", "source_id", "section"]:
            raise ValueError("Dòng đầu cần đúng ba cột question,source_id,section.")
        valid = {tuple(row) for row in conn.execute("SELECT id,section FROM grade_sources")}
        labels: dict[str, set[tuple[str, str]]] = {}
        for row in rows:
            if not row:
                continue
            if len(row) != 3:
                raise ValueError(f"Dòng {rows.line_num} cần đúng ba cột.")
            question, source, section = (field.strip() for field in row)
            if not 1 <= len(question) <= 500:
                raise ValueError(f"Dòng {rows.line_num} cần câu hỏi từ 1 đến 500 ký tự.")
            has_label = bool(source or section)
            if has_label and (source, section) not in valid:
                raise ValueError(f"Dòng {rows.line_num} có ID hoặc mục nguồn ngoài danh mục.")
            if question in labels and has_label != bool(labels[question]):
                raise ValueError(f"Dòng {rows.line_num} vừa gán nguồn vừa đánh dấu câu ngoài phạm vi.")
            targets = labels.setdefault(question, set())
            if has_label:
                targets.add((source, section))
            if len(labels) > 200:
                raise ValueError("Mỗi lượt nhận tối đa 200 câu hỏi.")
    except (UnicodeDecodeError, csv.Error) as exc:
        raise ValueError("Không đọc được CSV. Hãy dùng UTF-8 và kiểm tra dấu ngoặc kép.") from exc
    if not labels:
        raise ValueError("CSV chưa có câu hỏi.")
    return [Result(question, tuple(sorted(expected)),
                   tuple((hit["id"], hit["section"]) for hit in retrieve(conn, question, limit=3)))
            for question, expected in labels.items()]
