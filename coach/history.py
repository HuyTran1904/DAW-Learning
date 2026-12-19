"""Persist user-selected measurement snapshots, without audio samples."""
from contextlib import closing, contextmanager
from pathlib import Path
import json
import math
import sqlite3
from typing import Iterator

from .audio import Report
from .version_notes import create_tables, signal_id
from .version_analysis import version_metrics, PEAK, CANCELLED, FOLD


@contextmanager
def database(path: Path) -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("""CREATE TABLE IF NOT EXISTS versions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project TEXT NOT NULL, version TEXT NOT NULL, saved TEXT NOT NULL
            DEFAULT (strftime('%Y-%m-%d %H:%M:%S','now')), metrics TEXT NOT NULL,
            UNIQUE(project, version))""")
        conn.execute("""CREATE TABLE IF NOT EXISTS listening_reviews (
            baseline INTEGER NOT NULL REFERENCES versions(id) ON DELETE CASCADE,
            revision INTEGER NOT NULL REFERENCES versions(id) ON DELETE CASCADE,
            note TEXT NOT NULL, PRIMARY KEY(baseline, revision), CHECK(baseline != revision))""")
        create_tables(conn)
        yield conn


def snapshot(report: Report) -> dict[str, float | int | None]:
    def db(value: float) -> float | None:
        return 20 * math.log10(value) if value > 0 else None

    return {
        **({"Source start (s)": report.source_start, "Source duration (s)": report.source_duration}
           if report.source_duration is not None else {}),
        "Duration (s)": len(report.samples) / report.rate,
        "Sample rate (Hz)": report.rate, "Channels": report.samples.shape[1],
        "Sample peak (dBFS)": db(report.peak), "RMS (dBFS)": db(report.rms),
        "Integrated loudness (LUFS)": report.lufs, "Rail hits (samples)": report.rail_hits,
        **{f"{band} (%)": share for band, share in report.bands.items()},
    }


def save(path: Path, project: str, version: str, report: Report) -> None:
    labels = [project.strip(), version.strip()]
    if any(not name or len(name) > 100 for name in labels):
        raise ValueError("Tên dự án và phiên bản cần có từ 1 đến 100 ký tự.")
    metrics = snapshot(report)
    metrics.update(version_metrics(report))
    if report.peak_location is not None:
        frame, channel = report.peak_location
        metrics["First sample peak (s)"] = frame / report.rate
        metrics["Sample peak channel"] = channel + 1
    with database(path) as conn:
        try:
            saved = conn.execute("INSERT INTO versions(project,version,metrics) VALUES(?,?,?)",
                         (*labels, json.dumps(metrics, allow_nan=False)))
        except sqlite3.IntegrityError as exc:
            raise ValueError("Phiên bản này đã tồn tại. Hãy chọn tên khác.") from exc
        conn.execute("INSERT INTO version_signals(version_id, digest) VALUES(?,?)",
                     (saved.lastrowid, signal_id(report)))


def latest_decision(path: Path) -> tuple[str, str] | None:
    """Last inserted non-synthetic take with a saved listening decision."""
    with database(path) as conn:
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='grade_cases'").fetchone():
            return None
        for project, take, raw in conn.execute("SELECT project,take,payload FROM grade_cases ORDER BY rowid DESC"):
            try:
                case = json.loads(raw)
            except (ValueError, TypeError):
                continue
            if not isinstance(case, dict) or case.get("provenance") not in ("self-produced","user-submission","expert-reviewed"):
                continue
            revision = case.get("revision")
            if isinstance(revision, dict) and revision.get("choice") and str(case.get("reflection") or "").strip():
                return project, take
    return None


def projects(path: Path) -> list[str]:
    with database(path) as conn:
        return [row[0] for row in conn.execute("SELECT DISTINCT project FROM versions ORDER BY project")]


def latest_project_metrics(path: Path) -> list[tuple[str, str, dict]]:
    """Newest saved take per project, in reverse save order."""
    with database(path) as conn:
        rows = conn.execute("""SELECT project, version, metrics FROM versions
            WHERE id IN (SELECT MAX(id) FROM versions GROUP BY project) ORDER BY id DESC""")
        return [(project, version, json.loads(metrics)) for project, version, metrics in rows]


def practice_patterns(path: Path) -> list[dict]:
    """Count saved observations and distinguish current findings from past ones."""
    with database(path) as conn:
        rows = conn.execute("SELECT project, metrics FROM versions ORDER BY id DESC")
        seen = set()
        counts = {}
        for project, payload in rows:
            metrics = json.loads(payload)
            silent = "Sample peak (dBFS)" in metrics and metrics["Sample peak (dBFS)"] is None
            for label, observed in (("Bản xuất im lặng", silent),
                                    ("Mẫu chạm ngưỡng", (metrics.get("Rail hits (samples)") or 0)>0),
                                    ("Đỉnh nội suy 4× vượt 0 dBFS", (metrics.get(PEAK) or 0) > 0),
                                    ("Gộp mono giảm từ 6 dB trong 0,5 giây",
                                     metrics.get(CANCELLED) or (metrics.get(FOLD) or 0) <= -6)):
                if observed:
                    count = counts.setdefault(label, [0,set(),0])
                    count[0] += 1
                    count[1].add(project)
                    count[2] += project not in seen
            seen.add(project)
    return [{"Quan sát": label, "Phiên bản đã gặp": n, "Dự án đã gặp": len(projects),
             "Dự án còn gặp ở bản mới nhất": current} for label,(n,projects,current) in counts.items()]


def versions(path: Path, project: str) -> list[sqlite3.Row]:
    with database(path) as conn:
        conn.row_factory = sqlite3.Row
        return conn.execute("SELECT * FROM versions WHERE project=? ORDER BY id DESC", (project,)).fetchall()


def delete(path: Path, version_id: int) -> None:
    with database(path) as conn:
        conn.execute("DELETE FROM versions WHERE id=?", (version_id,))


def compare(before: dict, after: dict) -> list[dict]:
    rows = []
    for key in dict.fromkeys([*before, *after]):
        left, right = before.get(key), after.get(key)
        delta = None if left is None or right is None else right - left
        rows.append({"Chỉ số": key, "A": left, "B": right, "B − A": delta})
    return rows


def review_note(path: Path, baseline: int, revision: int) -> str:
    with database(path) as conn:
        row = conn.execute("SELECT note FROM listening_reviews WHERE baseline=? AND revision=?",
                           (baseline, revision)).fetchone()
        return row[0] if row else ""


def project_reviews(path: Path, project: str) -> list[dict]:
    with database(path) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute("""SELECT a.version AS baseline, b.version AS revision, r.note
            FROM listening_reviews r JOIN versions a ON a.id=r.baseline JOIN versions b ON b.id=r.revision
            WHERE b.project=? ORDER BY b.id DESC, a.id DESC""", (project,))]


def save_review(path: Path, baseline: int, revision: int, note: str) -> None:
    note = note.strip()
    if len(note) > 4000:
        raise ValueError("Nhận xét dài tối đa 4.000 ký tự.")
    with database(path) as conn:
        if not conn.execute("""SELECT 1 FROM versions a JOIN versions b ON a.project=b.project
                WHERE a.id=? AND b.id=? AND a.id!=b.id""", (baseline, revision)).fetchone():
            raise ValueError("Hãy chọn hai phiên bản khác nhau của cùng dự án.")
        if note:
            conn.execute("""INSERT INTO listening_reviews VALUES(?,?,?) ON CONFLICT(baseline, revision)
                         DO UPDATE SET note=excluded.note""", (baseline, revision, note))
        else:
            conn.execute("DELETE FROM listening_reviews WHERE baseline=? AND revision=?", (baseline, revision))
