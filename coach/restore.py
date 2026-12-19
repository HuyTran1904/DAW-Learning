"""Restore a local Coach snapshot with SQLite's atomic backup API."""
from contextlib import closing
from collections.abc import Callable
from datetime import date, timedelta
import json
import math
from pathlib import Path
import sqlite3
from tempfile import NamedTemporaryFile, TemporaryDirectory
from .abx_history import entries as abx_entries
from .weekly_goals import validate_records as validate_targets
from .weekly import validate_lesson_minutes


class RestoreCancelled(Exception):
    """The user declined the verified snapshot before any destination writes."""


def _object(raw: str, label: str) -> dict:
    try:
        value = json.loads(raw)
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError(f"Không đọc được JSON trong {label}.") from exc
    if not isinstance(value, dict):
        raise ValueError(f"Dữ liệu trong {label} phải là một đối tượng JSON.")
    return value


def _number(value: object) -> bool:
    return type(value) is int or (type(value) is float and math.isfinite(value))


def _check_records(conn: sqlite3.Connection, tables: set[str]) -> None:
    if "lesson_minutes" in tables:
        validate_lesson_minutes(conn)
    if "weekly_targets" in tables:
        validate_targets(conn)
    if "abx_sessions" in tables:
        abx_entries(conn)
    if "quiz_days" in tables:
        for day, missed, correct in conn.execute("SELECT day,had_error,last_correct FROM quiz_days"):
            if (not isinstance(day, str) or date.fromisoformat(day).isoformat() != day
                    or date.fromisoformat(day) > date.max - timedelta(days=14) or (missed, correct) not in ((0, 1), (1, 0), (1, 1))):
                raise ValueError("Lịch ôn kiến thức không hợp lệ.")
    durations = {}
    for key, raw in conn.execute("SELECT id,metrics FROM versions"):
        metrics = _object(raw, f"số đo phiên bản {key}")
        duration = metrics.get("Duration (s)")
        if (any(v is not None and not _number(v) for v in metrics.values())
                or (duration is not None and duration <= 0)):
            raise ValueError(f"Số đo phiên bản {key} không hợp lệ.")
        durations[key] = duration
    if "version_notes" in tables:
        for key, version, seconds, note in conn.execute("SELECT id,version_id,seconds,note FROM version_notes"):
            duration = durations.get(version)
            if (not _number(seconds) or duration is None or not 0 <= seconds < duration
                    or not isinstance(note, str) or not 1 <= len(note.strip()) <= 4000):
                raise ValueError(f"Kiểm tra nội dung và mốc nghe của ghi chú {key}.")
    if "grade_cases" in tables:
        for project, take, raw in conn.execute("SELECT project,take,payload FROM grade_cases"):
            case = _object(raw, "ca chấm")
            if (case.get("project") != project or case.get("take") != take
                    or not isinstance(case.get("grade"), dict)):
                raise ValueError("Ca chấm không khớp dự án hoặc lượt chấm.")
    if "grading_reviews" in tables:
        for (raw,) in conn.execute("SELECT payload FROM grading_reviews"):
            review = _object(raw, "phiếu duyệt")
            if (not isinstance(review.get("note"), dict) or "audit" not in review
                    or (review["audit"] is not None and not isinstance(review["audit"], dict))):
                raise ValueError("Thiếu phiếu nghe hoặc dữ liệu đối chiếu.")


def _check_storage(conn: sqlite3.Connection) -> set[str]:
    conn.execute("PRAGMA trusted_schema=OFF")
    if conn.execute("PRAGMA integrity_check").fetchone() != ("ok",):
        raise ValueError("Bản sao không toàn vẹn.")
    columns = {row[1] for row in conn.execute("PRAGMA table_info(versions)")}
    tables = {name for name, in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if "versions" not in tables or not {"id", "project", "version", "saved", "metrics"} <= columns:
        raise ValueError("Không tìm thấy bảng phiên bản của DAW Learning.")
    if conn.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("Bản sao có dữ liệu liên kết bị thiếu.")
    return tables


def validate(conn: sqlite3.Connection) -> int:
    _check_records(conn, _check_storage(conn))
    return conn.execute("SELECT count(*) FROM versions").fetchone()[0]


def inventory(conn: sqlite3.Connection) -> dict[str, int]:
    counts = {"Phiên bản": validate(conn)}
    tables = {name for name, in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    for table, title in (("first_session", "Mục lưu buổi đầu"), ("syllabus", "Bài trong đề cương"),
                         ("version_notes", "Ghi chú theo thời gian"), ("portfolio", "Hồ sơ Portfolio"),
                         ("listening_reviews", "Nhận xét A/B"), ("ear_attempts", "Lượt luyện tai"),
                         ("abx_sessions", "Phiên ABX"),
                         ("weekly_targets", "Tuần có chỉ tiêu"),
                         ("lesson_minutes", "Bài có ghi phút theo ngày"),
                         ("quiz_days", "Lượt ôn theo bài và ngày"),
                         ("lesson_progress", "Kỹ năng có ghi tiến độ"), ("grade_cases", "Ca chấm"),
                         ("grading_reviews", "Bản ghi duyệt")):
        counts[title] = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0] if table in tables else 0
    return counts


def checked_backup(path: Path) -> tuple[bytes, dict[str, int]]:
    with TemporaryDirectory() as folder:
        copy = Path(folder)/"practice.sqlite3"
        uri = path.resolve().as_uri()+"?mode=ro"
        with closing(sqlite3.connect(copy)) as target, closing(sqlite3.connect(uri, uri=True)) as conn:
            conn.backup(target)
            counts = inventory(target)
        return copy.read_bytes(), counts


def restore(source: Path, destination: Path, *,
            confirm: Callable[[dict[str, int]], bool] | None = None) -> Path | None:
    if destination.exists() and source.samefile(destination):
        raise ValueError("Hãy chọn bản sao khác thư viện hiện tại.")
    previous = None
    with closing(sqlite3.connect(source.resolve().as_uri()+"?mode=ro", uri=True)) as snapshot:
        snapshot.execute("BEGIN")
        counts = inventory(snapshot)
        if confirm is not None and not confirm(counts):
            raise RestoreCancelled
        if destination.exists():
            with closing(sqlite3.connect(destination.resolve().as_uri()+"?mode=ro", uri=True)) as old:
                with NamedTemporaryFile(dir=destination.parent, prefix="before-restore-",
                                        suffix=".sqlite3", delete=False) as temp:
                    previous = Path(temp.name)
                with closing(sqlite3.connect(previous)) as copy:
                    old.backup(copy)
                    # Preserve even malformed app records when recovering a readable database.
                    _check_storage(copy)
        with closing(sqlite3.connect(destination)) as active:
            def check_lock(status: int, remaining: int, total: int) -> None:
                if status in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                    raise ValueError("Thư viện đang được sử dụng. Dừng ứng dụng rồi thử lại.")

            snapshot.backup(active, progress=check_lock)
            validate(active)
    return previous
