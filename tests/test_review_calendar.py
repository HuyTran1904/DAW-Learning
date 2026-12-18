from datetime import date, datetime, timedelta
from pathlib import Path
from shutil import copyfile

from streamlit.testing.v1 import AppTest

from coach.course import import_course
from coach.ear_training import record
from coach.history import database
from coach.learner_report import learner_report, QuizPeriod
from coach.lesson_checks import CHECKS, SCHEMA, save_response
from coach.review_calendar import calendar_csv, upcoming
from coach.weekly import LOCAL_ZONE


def test_backlog_and_boundary_use_earliest_due_without_leaking_notes(tmp_path: Path) -> None:
    path = tmp_path / "library.db"
    day = date(2026, 12, 28)
    import_course(path, "lesson,skill,resource,due\nprivate,piano_triads,local,2026-12-27\n"
                        "another,piano_triads,hidden,2026-12-29\nextra,keys,private,2027-01-04")
    save_response(path, "signal_flow", CHECKS["signal_flow"].answer, day=day)
    record(path, "Cao độ", 0, 2, 1, 1)
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved='2026-12-26 17:00:00'")
    items = upcoming(path, day)
    assert [x.due for x in items] == [date(2026,12,27), date(2026,12,30), date(2027,1,3)]
    assert items[0].skill == "pulse" and items[0].status(day) == "Trễ 1 ngày"
    assert items[-1].topic == "Cao độ"
    text = calendar_csv(items, day).decode("utf-8-sig")
    assert "private" not in text and "hidden" not in text and "Cao độ" in text


def test_quiz_period_includes_returns_after_previous_period(tmp_path: Path) -> None:
    path = tmp_path / "library.db"
    today = date(2026, 12, 28)
    quiz = CHECKS["pulse"]
    for offset, choice in ((-7,quiz.answer), (-6,quiz.answer), (-5,quiz.alternative),
                           (-5,quiz.answer), (0,quiz.alternative), (1,quiz.answer)):
        save_response(path, quiz.skill, choice, day=today+timedelta(days=offset))
    assert learner_report(path, today, 7).quizzes == [QuizPeriod("pulse", 3, 1, 1, 1, 3, 1)]
    assert learner_report(path, today, 28).quizzes == [QuizPeriod("pulse", 4, 2, 1, 1, 3, 1)]


def test_legacy_undated_error_and_calendar_navigation(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    path = tmp_path / "practice.sqlite3"
    with database(path) as conn:
        conn.execute(SCHEMA)
        conn.execute("INSERT INTO lesson_checks VALUES('pulse',1,?)", (CHECKS["pulse"].alternative,))
    assert upcoming(path, datetime.now(LOCAL_ZONE).date())[0].due is None
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Lịch học ngày").run()
    app.button(key="calendar-lesson").click().run()
    assert app.selectbox(key="selected_skill").value == "pulse" and not app.exception
