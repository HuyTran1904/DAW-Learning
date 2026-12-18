from datetime import date, datetime, timedelta
from pathlib import Path
from shutil import copyfile
import sqlite3

import pytest
from streamlit.testing.v1 import AppTest

from coach.daily_practice import daily_practice
from coach.history import database
from coach.lesson_checks import (CHECKS, SCHEMA, due_quizzes, needs_review, responses,
                                 review_schedule, save_response)
from coach.planner import Budget
from coach.priorities import prioritize
from coach.progress import LessonProgress, load_progress
from coach.restore import restore
from coach.settings_ui import checked_backup, erase_library
from coach.weekly import LOCAL_ZONE


def test_spacing_and_same_day_correction(tmp_path: Path) -> None:
    path = tmp_path / "quiz.sqlite3"
    day = date(2026, 12, 29)
    quiz = CHECKS["pulse"]
    for expected in (2, 4, 7, 14, 14):
        save_response(path, quiz.skill, quiz.answer, day=day)
        save_response(path, quiz.skill, quiz.answer, day=day)
        due = day + timedelta(days=expected)
        save_response(path, quiz.skill, quiz.answer, day=day + timedelta(days=1))
        assert not due_quizzes(path, due - timedelta(days=1))
        assert due_quizzes(path, due) == {"pulse": due}
        day = due
    save_response(path, "pulse", quiz.alternative, day=day)
    assert needs_review(path) == {"pulse"}
    assert due_quizzes(path, day) == {"pulse": day}
    save_response(path, "pulse", quiz.answer, day=day)
    assert not needs_review(path) and not due_quizzes(path, day)
    assert review_schedule(path)["pulse"].due == day + timedelta(days=1)
    assert review_schedule(path)["pulse"].days == 11
    assert not load_progress(path)


def test_old_library_and_atomic_save_restore(tmp_path: Path) -> None:
    path = tmp_path / "old.db"
    check = CHECKS["pulse"]
    with database(path) as conn:
        conn.execute(SCHEMA)
        conn.execute("INSERT INTO lesson_checks VALUES('pulse',1,?)", (check.answer,))
    assert responses(path)["pulse"] == check.answer and not review_schedule(path)
    with database(path) as conn:
        conn.execute("""CREATE TRIGGER fail_save BEFORE INSERT ON lesson_checks
                     BEGIN SELECT RAISE(ABORT, 'failed'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        save_response(path, "pulse", check.alternative)
    assert not review_schedule(path)
    with database(path) as conn:
        conn.execute("DROP TRIGGER fail_save")
    save_response(path, "pulse", check.answer)
    data, counts = checked_backup(path)
    assert counts["Lượt ôn theo bài và ngày"] == 1
    source = tmp_path / "copy.db"
    source.write_bytes(data)
    restored = tmp_path / "restored.db"
    restore(source, restored)
    assert review_schedule(path) == review_schedule(restored)
    erase_library(restored)
    assert not review_schedule(restored) and not responses(restored)
    with database(path) as conn:
        conn.execute("UPDATE quiz_days SET day='broken'")
    with pytest.raises(ValueError):
        checked_backup(path)


def test_priority_honours_deadlines_evidence_and_completed_lessons(tmp_path: Path) -> None:
    day = date(2026, 10, 1)
    reviews = {"pulse": day}
    done = {"pulse": LessonProgress(True, True, True)}
    assert prioritize(done, [], scheduled=reviews)[0].skill == "pulse"
    assert prioritize({}, [], {"signal_flow": day.isoformat()}, study_day=day,
                      scheduled=reviews)[0].skill == "signal_flow"
    assert prioritize({}, [], quiz_review={"signal_flow"},
                      scheduled=reviews)[0].skill == "signal_flow"
    path = tmp_path / "study.db"
    save_response(path, "pulse", CHECKS["pulse"].answer, day=day)
    plan = daily_practice(path, day + timedelta(days=2), Budget(10, 0, 0, 0))
    assert len(plan.lessons) == 1 and plan.lessons[0][1] == 10
    assert "03/10/2026" in plan.lessons[0][0].reason


def test_due_review_hides_previous_answer_and_reschedules(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    path = tmp_path / "practice.sqlite3"
    check = CHECKS["pulse"]
    today = datetime.now(LOCAL_ZONE).date()
    save_response(path, "pulse", check.answer, day=today - timedelta(days=2))
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Bài tập và tiến độ").run()
    next(s for s in app.selectbox if s.label == "Lọc bài").set_value("Đến lịch ôn kiến thức").run()
    assert len(app.dataframe[0].value) == 1
    app.sidebar.radio[0].set_value("Cây kỹ năng").run()
    app.button(key="priority_pulse").click().run()
    question = next(s for s in app.selectbox if s.label == check.question)
    assert question.value is None
    assert not any(check.explanation in item.value for item in app.markdown)
    question.set_value(check.answer)
    next(b for b in app.button if b.label == "Kiểm tra và lưu").click().run()
    assert review_schedule(path)["pulse"].due == today + timedelta(days=4)
    assert any(check.explanation in item.value for item in app.markdown)
    assert not app.exception
