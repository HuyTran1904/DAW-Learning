"""Local, time-anchored listening notes. No audio is persisted."""
from hashlib import sha256
from io import BytesIO
import json
import math
import sqlite3

import numpy as np
import soundfile as sf

from .audio import Report


def create_tables(conn: sqlite3.Connection) -> None:
    conn.execute("""CREATE TABLE IF NOT EXISTS version_signals (
        version_id INTEGER PRIMARY KEY REFERENCES versions(id) ON DELETE CASCADE,
        digest TEXT NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS version_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        version_id INTEGER NOT NULL REFERENCES versions(id) ON DELETE CASCADE,
        seconds REAL NOT NULL CHECK(seconds >= 0),
        note TEXT NOT NULL CHECK(length(note) BETWEEN 1 AND 4000))""")
    conn.execute("CREATE INDEX IF NOT EXISTS notes_by_version ON version_notes(version_id, seconds)")


def signal_id(report: Report) -> str:
    samples = np.ascontiguousarray(report.samples, dtype="<f8")
    key = sha256(f"{report.rate}/{samples.shape[1]}/".encode("ascii"))
    key.update(memoryview(samples).cast("B"))
    return key.hexdigest()


def excerpt(report: Report, expected: str, seconds: float) -> bytes:
    if signal_id(report) != expected:
        raise ValueError("Tín hiệu khác phiên bản đã lưu. Chọn lại đúng bản xuất.")
    if not 0 <= seconds < len(report.samples)/report.rate:
        raise ValueError("Mốc nghe nằm ngoài bản xuất.")
    start = int(seconds * report.rate)
    output = BytesIO()
    sf.write(output, report.samples[start:start+5*report.rate], report.rate, format="WAV", subtype="FLOAT")
    return output.getvalue()


def project_notes(conn: sqlite3.Connection, project: str) -> list[dict]:
    rows = conn.execute("""SELECT n.id,v.version,n.seconds,n.note FROM version_notes n
        JOIN versions v ON v.id=n.version_id WHERE v.project=? ORDER BY v.id DESC,n.seconds,n.id""", (project,))
    return [dict(id=key, version=version, seconds=seconds, note=note) for key, version, seconds, note in rows]


def save_note(conn: sqlite3.Connection, version_id: int, seconds: float, text: str,
              note_id: int | None = None) -> int:
    text = text.strip()
    if not 1 <= len(text) <= 4000 or "\x00" in text:
        raise ValueError("Nhập ghi chú từ 1 đến 4.000 ký tự.")
    row = conn.execute("SELECT metrics FROM versions WHERE id=?", (version_id,)).fetchone()
    if not row:
        raise ValueError("Phiên bản không còn trong thư viện.")
    duration = json.loads(row[0]).get("Duration (s)")
    if type(duration) not in (int, float) or not math.isfinite(duration) or duration <= 0:
        raise ValueError("Thiếu thời lượng hợp lệ. Phân tích lại tệp và lưu một phiên bản mới.")
    if not math.isfinite(seconds) or not 0 <= seconds < duration:
        raise ValueError(f"Mốc nghe phải từ 0 đến trước {duration:.6g} giây.")
    if note_id is None:
        saved = conn.execute("INSERT INTO version_notes(version_id,seconds,note) VALUES(?,?,?)", (version_id, seconds, text))
        return int(saved.lastrowid)
    else:
        updated = conn.execute("UPDATE version_notes SET seconds=?,note=? WHERE id=? AND version_id=?",
                               (seconds, text, note_id, version_id))
        if not updated.rowcount:
            raise ValueError("Ghi chú không còn thuộc phiên bản này.")
        return note_id


def delete_note(conn: sqlite3.Connection, version_id: int, note_id: int) -> None:
    conn.execute("DELETE FROM version_notes WHERE id=? AND version_id=?", (note_id, version_id))
