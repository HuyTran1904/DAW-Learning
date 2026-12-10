"""Map the learner's syllabus and target dates to stable skill identifiers."""
import csv
from datetime import date
from io import StringIO
from pathlib import Path

from .curriculum import BY_ID
from .history import database


def mappings(path: Path) -> list[tuple]:
    with database(path) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS syllabus (
            lesson TEXT PRIMARY KEY, skill TEXT NOT NULL, resource TEXT NOT NULL, due TEXT NOT NULL)""")
        return conn.execute("SELECT lesson,skill,resource,due FROM syllabus ORDER BY lesson").fetchall()


def import_course(path: Path, source: str) -> int:
    try:
        reader = csv.DictReader(StringIO(source.strip().lstrip("\ufeff")), strict=True)
        fields = reader.fieldnames or []
        if sorted(fields) != ["due", "lesson", "resource", "skill"]:
            raise ValueError("Dòng tiêu đề cần đúng bốn cột lesson,skill,resource,due, mỗi cột một lần.")
        rows = list(reader)
    except csv.Error as exc:
        raise ValueError("CSV không hợp lệ. Kiểm tra dấu ngoặc kép và độ dài trường.") from exc
    if not 1 <= len(rows) <= 500:
        raise ValueError("Nhập từ 1 đến 500 dòng bài học.")
    prepared = []
    for i, row in enumerate(rows, 2):
        if set(row) != {"lesson","skill","resource","due"} or any(v is None for v in row.values()):
            raise ValueError(f"Dòng {i}: cần các cột lesson,skill,resource,due.")
        lesson, skill, resource, due = (row[k].strip() for k in ("lesson","skill","resource","due"))
        if not lesson or skill not in BY_ID or len(lesson)>200 or len(resource)>2000:
            raise ValueError(f"Dòng {i}: kiểm tra tên bài, mã kỹ năng hoặc tài liệu.")
        if due:
            try:
                due = date.fromisoformat(due).isoformat()
            except ValueError as exc:
                raise ValueError(f"Dòng {i}: nhập hạn học theo dạng YYYY-MM-DD.") from exc
        prepared.append((lesson,skill,resource,due))
    if len({r[0] for r in prepared}) != len(rows):
        raise ValueError("Tên bài trong đề cương phải khác nhau.")
    mappings(path)
    with database(path) as conn:
        conn.executemany("INSERT OR REPLACE INTO syllabus VALUES(?,?,?,?)", prepared)
    return len(rows)


def remove_lesson(path: Path, lesson: str) -> None:
    with database(path) as conn:
        conn.execute("DELETE FROM syllabus WHERE lesson=?", (lesson,))


def deadlines(rows: list[tuple]) -> dict[str,str]:
    result = {}
    for _, skill, _, due in rows:
        if due:
            result[skill] = min(due, result.get(skill,due))
    return result
