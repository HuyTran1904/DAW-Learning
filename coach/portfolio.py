"""Portfolio records are independent of the lifetime of analysis snapshots."""
from dataclasses import asdict, dataclass
from pathlib import Path
import sqlite3

from .history import database


TYPES = ("Beat", "Instrumental", "Piano Cover", "Vocal Cover", "Original Song",
         "Arrangement", "Mixing Exercise", "Mastering Exercise")
STATUSES = ("Ý tưởng", "Đang làm", "Cần sửa", "Hoàn thành")


@dataclass(frozen=True)
class Profile:
    kind: str = TYPES[0]
    status: str = STATUSES[0]
    genre: str = ""
    bpm: float | None = None
    musical_key: str = ""
    objective: str = ""
    references: str = ""
    files: str = ""
    reflection: str = ""


def _schema(conn: sqlite3.Connection) -> None:
    conn.execute("""CREATE TABLE IF NOT EXISTS portfolio (
        project TEXT PRIMARY KEY, kind TEXT NOT NULL, status TEXT NOT NULL,
        genre TEXT, bpm REAL, musical_key TEXT, objective TEXT, refs TEXT,
        files TEXT, reflection TEXT)""")


def catalog(path: Path) -> dict[str, Profile | None]:
    with database(path) as conn:
        _schema(conn)
        entries = dict.fromkeys(row[0] for row in conn.execute("SELECT DISTINCT project FROM versions"))
        for project, *values in conn.execute("SELECT project,kind,status,genre,bpm,musical_key,objective,refs,files,reflection FROM portfolio"):
            entries[project] = Profile(*values)
        return dict(sorted(entries.items()))


class StaleProfile(ValueError):
    """Another editor updated this portfolio."""


def save_profile(path: Path, project: str, profile: Profile, *,
                 expected: Profile | None = None, require_match: bool = False) -> None:
    project = project.strip()
    if not 1 <= len(project) <= 100:
        raise ValueError("Tên dự án cần có từ 1 đến 100 ký tự.")
    if profile.kind not in TYPES or profile.status not in STATUSES:
        raise ValueError("Loại hoặc trạng thái dự án không hợp lệ.")
    if profile.bpm is not None and not 0 < profile.bpm <= 999:
        raise ValueError("BPM cần lớn hơn 0 và không vượt quá 999.")
    values = asdict(profile)
    if any(isinstance(value, str) and len(value) > 4000 for value in values.values()):
        raise ValueError("Mỗi trường tối đa 4.000 ký tự.")
    with database(path) as conn:
        _schema(conn)
        if require_match:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("""SELECT kind,status,genre,bpm,musical_key,objective,refs,files,reflection
                                  FROM portfolio WHERE project=?""", (project,)).fetchone()
            if (Profile(*row) if row else None) != expected:
                raise StaleProfile
        conn.execute("INSERT OR REPLACE INTO portfolio VALUES(?,?,?,?,?,?,?,?,?,?)", (project, *values.values()))


def delete_profile(path: Path, project: str) -> None:
    with database(path) as conn:
        _schema(conn)
        conn.execute("DELETE FROM portfolio WHERE project=?", (project,))
