from datetime import date, datetime, timedelta
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from coach.daily_practice import daily_practice
from coach.ear_training import record
from coach.first_session import save_session
from coach.history import database
from coach.lesson_checks import CHECKS, responses, save_response
from coach.mentor import mentor_day, planned_practice
from coach.planner import Budget, save_plan
from coach.progress import load_progress
from coach.weekly import LOCAL_ZONE


def test_schedule_reserves_review_time(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    day = date(2026,12,17)
    save_session(path, {"target":"piano_triads", "short":"Tập đàn"})
    budget = Budget(30, 5, 0, 0)
    save_plan(path, day, budget, "Tập nhịp")
    record(path, "Tiết tấu", 0, 0, 1, 0)
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved=?", ((day-timedelta(days=3)).isoformat()+" 00:00:00",))
    context = mentor_day(path, day)
    assert context.goal == "Tập nhịp" and context.target == "piano_triads"
    assert context.plan == daily_practice(path, day, budget)
    assert context.plan.review_minutes == 5
    task, minutes = context.plan.lessons[0]
    assert task.skill == "pulse" and minutes == 10
    practice = planned_practice(task, minutes, context.goal)
    assert practice.reason == task.reason and "A/B" in practice.action
    assert planned_practice(task, 15, context.goal).action == task.action
    save_response(path, "signal_flow", CHECKS["signal_flow"].alternative)
    assert mentor_day(path,day).plan.lessons[0][0].skill == "signal_flow"


def open_daily(tmp_path: Path) -> AppTest:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    app.radio(key="page").set_value("Gia sư sản xuất nhạc").run()
    next(r for r in app.radio if r.label=="Nội dung buổi học").set_value("Luyện theo lịch hôm nay").run()
    return app


def test_quiz_offline_and_open_lesson(tmp_path: Path) -> None:
    path = tmp_path/"practice.sqlite3"
    save_session(path, {"target":"piano_triads", "minutes":"10"})
    with patch("coach.tutor.LocalOllama._post", side_effect=AssertionError("Unexpected inference")):
        app = open_daily(tmp_path)
        assert app.get("audio") and not app.exception
        assert app.selectbox[0].value == "pulse"
        check = CHECKS["pulse"]
        for answer in (check.alternative, check.answer):
            next(w for w in app.selectbox if w.label==check.question).set_value(answer)
            next(b for b in app.button if b.label=="Kiểm tra và lưu").click().run()
            assert responses(path)["pulse"] == answer
            assert any(check.explanation in m.value for m in app.markdown)
        assert not load_progress(path)
        app.button(key="mentor-daily-lesson").click().run()
        assert app.selectbox(key="selected_skill").value == "pulse"


def test_zero_budget_redirects_to_planner(tmp_path: Path) -> None:
    save_plan(tmp_path/"practice.sqlite3", datetime.now(LOCAL_ZONE).date(), Budget(5,5,0,0), "")
    app = open_daily(tmp_path)
    assert not app.get("audio") and app.info
    next(b for b in app.button if b.label=="Điều chỉnh lịch học ngày").click().run()
    assert app.radio(key="page").value == "Lịch học ngày"
