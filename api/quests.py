"""Read-only verified EQ counts shared by home and the listening room."""
import sqlite3

MIN_PLAY_MS = 500


def eq_counts(db: sqlite3.Connection, today: str) -> tuple[int, int, int, int]:
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='daily_playback'").fetchone():
        return 0, 0, 0, 0
    return db.execute("""
            WITH valid AS (
                SELECT id FROM daily_playback WHERE milliseconds>=? GROUP BY id HAVING count(*)=3
            )
            SELECT count(v.id), count(v.id) FILTER(WHERE x=guess),
                   count(v.id) FILTER(WHERE day=?), count(*)-count(v.id)
            FROM daily_eq_v1 t LEFT JOIN valid v ON t.id=v.id
            WHERE guess IN ('A','B')""", (MIN_PLAY_MS, today)).fetchone()
