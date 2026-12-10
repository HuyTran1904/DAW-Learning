"""One human rubric review per skill and saved performance version."""
from pathlib import Path
import sqlite3

from .curriculum import BY_ID
from .history import database


RATINGS = ("Cần luyện lại", "Đạt khi có hướng dẫn", "Tự thực hiện được")


def _schema(conn: sqlite3.Connection) -> None:
    conn.execute("""CREATE TABLE IF NOT EXISTS skill_reviews (
        skill TEXT NOT NULL, take INTEGER NOT NULL REFERENCES versions(id) ON DELETE CASCADE,
        execution TEXT NOT NULL, explanation TEXT NOT NULL, evidence TEXT NOT NULL,
        PRIMARY KEY(skill,take))""")


def reviews(path: Path, skill: str) -> list[sqlite3.Row]:
    with database(path) as conn:
        _schema(conn)
        conn.row_factory = sqlite3.Row
        return conn.execute("""SELECT v.project,v.version,r.* FROM skill_reviews r
            JOIN versions v ON v.id=r.take WHERE skill=? ORDER BY v.id DESC""", (skill,)).fetchall()


def save(path: Path, skill: str, take: int, execution: str, explanation: str, evidence: str) -> None:
    if skill not in BY_ID or execution not in RATINGS or explanation not in RATINGS:
        raise ValueError("Bài học hoặc mức đánh giá không hợp lệ.")
    evidence = evidence.strip()
    if not 1 <= len(evidence) <= 2000:
        raise ValueError("Ghi minh chứng nghe được, tối đa 2.000 ký tự.")
    with database(path) as conn:
        _schema(conn)
        try:
            conn.execute("INSERT OR REPLACE INTO skill_reviews VALUES(?,?,?,?,?)",
                         (skill, take, execution, explanation, evidence))
        except sqlite3.IntegrityError as exc:
            raise ValueError("Phiên bản đã bị xóa. Hãy chọn một phiên bản khác.") from exc


def remove(path: Path, skill: str, take: int) -> None:
    with database(path) as conn:
        _schema(conn)
        conn.execute("DELETE FROM skill_reviews WHERE skill=? AND take=?", (skill, take))
