"""One human rubric review per skill and saved performance version."""
from dataclasses import dataclass
from pathlib import Path
import sqlite3

from .curriculum import BY_ID
from .history import database


RATINGS = ("Cần luyện lại", "Đạt khi có hướng dẫn", "Tự thực hiện được")


@dataclass(frozen=True)
class PracticeEvidence:
    skill: str
    execution: str
    explanation: str
    previous_execution: str | None
    previous_explanation: str | None
    versions: int
    copies: int
    independent: int
    confirmed: bool
    unverified: int

    @property
    def needs_practice(self) -> bool:
        return self.execution != RATINGS[-1] or self.explanation != RATINGS[-1]

    @property
    def focus(self) -> str:
        if self.execution != RATINGS[-1] and self.explanation != RATINGS[-1]:
            return "Thực hiện và giải thích"
        if self.execution != RATINGS[-1]:
            return "Thực hiện"
        if self.explanation != RATINGS[-1]:
            return "Giải thích"
        if self.confirmed:
            return "Đã xác nhận"
        return "Kiểm tra khả năng lặp lại" if self.independent < 2 else "Đối chiếu hai lần luyện"

    @property
    def action(self) -> str:
        if self.execution != RATINGS[-1]:
            extra = " Ghi mốc và lý do chọn bản." if self.explanation != RATINGS[-1] else ""
            return BY_ID[self.skill].assignment + extra
        if self.explanation != RATINGS[-1]:
            return "Ghi một mốc, mô tả điều nghe thấy và cách kiểm tra. " + BY_ID[self.skill].assessment
        if self.confirmed:
            return "Thử cùng kỹ năng trên một dự án khác và kiểm tra lại ở cùng mức nghe."
        if self.independent < 2:
            return "Làm lại trên một đoạn khác, lưu bản mới rồi đánh giá cả hai tiêu chí."
        return "Nghe lại hai bản, kiểm tra chúng thuộc hai lần luyện riêng trước khi xác nhận."

    @property
    def reason(self) -> str:
        return (f"Bản lưu mới nhất đã đánh giá có mức thực hiện “{self.execution}” "
                f"và giải thích “{self.explanation}”. Đây là tự đánh giá theo phiên bản.")


def practice_evidence(path: Path, project: str | None = None) -> dict[str, PracticeEvidence]:
    """Order by saved version, never by the time a learner edited an old assessment."""
    with database(path) as conn:
        _schema(conn)
        rows = conn.execute("""SELECT r.skill,r.take,r.execution,r.explanation,s.digest,m.skill IS NOT NULL
            FROM skill_reviews r LEFT JOIN version_signals s ON s.version_id=r.take
            JOIN versions v ON v.id=r.take LEFT JOIN valid_mastery m ON m.skill=r.skill
            WHERE (? IS NULL OR v.project=?) ORDER BY r.take DESC""", (project, project)).fetchall()
    groups: dict[str, list[tuple]] = {}
    for row in rows:
        if row[0] in BY_ID:
            groups.setdefault(row[0], []).append(row)
    result = {}
    for skill, records in groups.items():
        unique: dict[str | int, tuple] = {}
        for row in records:
            unique.setdefault(row[4] or row[1], row)
        distinct = list(unique.values())
        last = distinct[0]
        prev = distinct[1][2:4] if len(distinct) > 1 else (None, None)
        result[skill] = PracticeEvidence(
            skill, last[2], last[3], *prev, len(records), len(records)-len(distinct),
            len({r[4] or r[1] for r in records if r[2] == r[3] == RATINGS[-1]}),
            bool(last[5]), sum(r[4] is None for r in records))
    return result


def _schema(conn: sqlite3.Connection) -> None:
    conn.execute("""CREATE TABLE IF NOT EXISTS skill_reviews (
        skill TEXT NOT NULL, take INTEGER NOT NULL REFERENCES versions(id) ON DELETE CASCADE,
        execution TEXT NOT NULL, explanation TEXT NOT NULL, evidence TEXT NOT NULL,
        PRIMARY KEY(skill,take))""")
    conn.execute("""CREATE TABLE IF NOT EXISTS mastery (
        skill TEXT PRIMARY KEY, first INTEGER NOT NULL, second INTEGER NOT NULL, rationale TEXT NOT NULL,
        CHECK(first != second),
        FOREIGN KEY(skill,first) REFERENCES skill_reviews(skill,take) ON DELETE CASCADE,
        FOREIGN KEY(skill,second) REFERENCES skill_reviews(skill,take) ON DELETE CASCADE)""")
    # Preserve historical records. Exclude pairs known to be the same decoded signal.
    conn.execute("""CREATE TEMP VIEW IF NOT EXISTS valid_mastery AS
        SELECT m.* FROM mastery m
        LEFT JOIN version_signals a ON a.version_id=m.first
        LEFT JOIN version_signals b ON b.version_id=m.second
        WHERE a.digest IS NULL OR b.digest IS NULL OR a.digest<>b.digest""")


def mastery(path: Path, skill: str) -> str | None:
    with database(path) as conn:
        _schema(conn)
        row = conn.execute("SELECT rationale FROM valid_mastery WHERE skill=?", (skill,)).fetchone()
        return row[0] if row else None


def mastery_evidence(path: Path, skill: str) -> list[sqlite3.Row]:
    """Return the cited takes in the order selected by the learner."""
    with database(path) as conn:
        _schema(conn)
        conn.row_factory = sqlite3.Row
        return conn.execute("""
            SELECT m.rationale, v.project, v.version, r.evidence
            FROM valid_mastery m
            JOIN skill_reviews r ON r.skill=m.skill AND r.take IN (m.first, m.second)
            JOIN versions v ON v.id=r.take
            WHERE m.skill=?
            ORDER BY CASE WHEN r.take=m.first THEN 0 ELSE 1 END
        """, (skill,)).fetchall()


def confirm_mastery(path: Path, skill: str, first: int, second: int, rationale: str) -> None:
    if first == second or not 0 < len(rationale.strip()) <= 2000:
        raise ValueError("Chọn hai lần thực hành riêng và ghi lý do xác nhận.")
    with database(path) as conn:
        _schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        count, = conn.execute("""SELECT COUNT(*) FROM skill_reviews WHERE skill=? AND take IN (?,?)
              AND execution=? AND explanation=?""", (skill, first, second, RATINGS[-1], RATINGS[-1])).fetchone()
        if count != 2:
            raise ValueError("Hai lần thực hành cần được chấm tự thực hiện ở cả hai tiêu chí.")
        if conn.execute("""SELECT 1 FROM version_signals a JOIN version_signals b ON a.digest=b.digest
                           WHERE a.version_id=? AND b.version_id=?""", (first, second)).fetchone():
            raise ValueError("Hai phiên bản trùng tín hiệu âm thanh. Hãy chọn một lần thu khác.")
        conn.execute("INSERT OR REPLACE INTO mastery VALUES(?,?,?,?)", (skill,first,second,rationale.strip()))


def revoke_mastery(path: Path, skill: str) -> None:
    with database(path) as conn:
        _schema(conn)
        conn.execute("DELETE FROM mastery WHERE skill=?", (skill,))


def reviews(path: Path, skill: str) -> list[sqlite3.Row]:
    with database(path) as conn:
        _schema(conn)
        conn.row_factory = sqlite3.Row
        return conn.execute("""SELECT v.project,v.version,r.*,s.digest FROM skill_reviews r
            JOIN versions v ON v.id=r.take LEFT JOIN version_signals s ON s.version_id=v.id
            WHERE skill=? ORDER BY v.id DESC""", (skill,)).fetchall()


def review_summary(path: Path) -> dict[str, tuple[int,int,bool]]:
    return {k: (r.versions, r.independent, r.confirmed) for k, r in practice_evidence(path).items()}


def save(path: Path, skill: str, take: int, execution: str, explanation: str, evidence: str) -> None:
    if skill not in BY_ID or execution not in RATINGS or explanation not in RATINGS:
        raise ValueError("Bài học hoặc mức đánh giá không hợp lệ.")
    evidence = evidence.strip()
    if not 1 <= len(evidence) <= 2000:
        raise ValueError("Ghi minh chứng nghe được, tối đa 2.000 ký tự.")
    with database(path) as conn:
        _schema(conn)
        try:
            conn.execute("""INSERT INTO skill_reviews(skill,take,execution,explanation,evidence)
                         VALUES(?,?,?,?,?) ON CONFLICT(skill,take) DO UPDATE SET
                         execution=excluded.execution, explanation=excluded.explanation,
                         evidence=excluded.evidence""",
                         (skill, take, execution, explanation, evidence))
            if execution != RATINGS[-1] or explanation != RATINGS[-1]:
                conn.execute("DELETE FROM mastery WHERE skill=? AND ? IN (first,second)",
                             (skill, take))
        except sqlite3.IntegrityError as exc:
            raise ValueError("Phiên bản đã bị xóa. Hãy chọn một phiên bản khác.") from exc


def remove(path: Path, skill: str, take: int) -> None:
    with database(path) as conn:
        _schema(conn)
        conn.execute("DELETE FROM skill_reviews WHERE skill=? AND take=?", (skill, take))
