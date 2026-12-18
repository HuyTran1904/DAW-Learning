from datetime import date
import json
from pathlib import Path
from shutil import copyfile

from streamlit.testing.v1 import AppTest

from coach.ear_training import SCHEMA
from coach.history import database
from coach.imitation import TAPS
from coach.lesson_checks import DAY_SCHEMA, REVISION
from coach.month_review import month_review
from coach.weekly import record_day


def test_calendar_and_privacy(tmp_path: Path) -> None:
    path = tmp_path / "practice.sqlite3"
    today = date(2024, 3, 30)
    record_day(path, today, 0, "private note")
    report = month_review(path, today, today)
    assert report.previous.end == date(2024, 2, 29)
    assert report.current.minutes == 0 and report.previous.minutes is None
    assert b"private note" not in report.download()
    assert json.loads(report.download())["current"]["logged_days"] == 1
    assert month_review(path, date(2024, 4, 1), today) is None
    feb = month_review(path, date(2024, 2, 10), today)
    assert feb.previous.end == date(2024, 1, 31)


def test_first_tries_recovery_and_latest_level(tmp_path: Path) -> None:
    path = tmp_path / "practice.sqlite3"
    with database(path) as conn:
        conn.execute(SCHEMA)
        conn.executemany("INSERT INTO ear_attempts VALUES(?,?,?,?,1,?)", [
            ("Swing", 0, 0, 1, "2025-12-01 05:00:00"),
            ("Swing", 1, 0, 1, "2025-12-31 16:59:59"),
            ("Swing", 2, 0, 0, "2025-12-31 17:00:00"),
            ("Swing", 3, 0, 1, "2025-12-31 17:00:00"),
            ("Swing", 4, 0, 0, "2026-01-01 17:00:00"),
            ("Swing", 5, 1, 1, "2026-01-01 17:05:00"),
            (TAPS, 0, 0, 0, "2026-01-02 16:59:59"),
            (TAPS, 1, 0, 1, "2026-01-02 17:00:00"),
        ])
    today = date(2026, 1, 2)
    report = month_review(path, today, today)
    assert report.previous.end == date(2025, 12, 2)
    swing, higher, taps = report.rows
    assert (swing.previous_days, swing.days, swing.passed, swing.recovered) == (1, 2, 0, 1)
    assert higher.level == 2 and higher.passed == 1
    assert report.suggestions() == [taps] and taps.skill == "pulse"
    assert taps.last == today


def test_quiz_only_month_navigation(tmp_path: Path) -> None:
    path = tmp_path / "practice.sqlite3"
    with database(path) as conn:
        conn.execute(DAY_SCHEMA)
        conn.executemany("INSERT INTO quiz_days VALUES(?,?,?,?,?)", [
            ("groove", REVISION, "2024-04-01", 1, 1),
            ("groove", REVISION, "2024-04-02", 1, 0),
            ("groove", REVISION, "2024-05-01", 0, 1),
            ("keys", REVISION-1, "2024-04-01", 1, 0),
        ])
    selected = date(2024, 4, 1)
    report = month_review(path, selected, date(2024, 6, 1))
    row, = report.rows
    assert row.recovered == 1 and row.unresolved and row.days == 2
    app = AppTest.from_string(
        f"from pathlib import Path\nfrom coach.overview_ui import monthly_page\nmonthly_page(Path({str(path)!r}))",
        default_timeout=15).run()
    app.date_input[0].set_value(selected).run()
    assert not app.exception and not app.info
    next(b for b in app.button if b.label == "Mở bài liên quan").click().run()
    assert app.session_state["selected_skill"] == "groove"
    assert app.session_state["page"] == "Cây kỹ năng"


def test_month_to_ear_practice(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    with database(tmp_path / "practice.sqlite3") as conn:
        conn.execute(SCHEMA)
        conn.execute("INSERT INTO ear_attempts(topic,trial,level,answer,correct) VALUES(?,0,0,0,1)",
                     ("Attack của synth",))
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Tổng kết tháng").run()
    next(b for b in app.button if b.label == "Luyện lại chủ đề").click().run()
    assert not app.exception and app.selectbox(key="ear_topic").value == "Attack của synth"
