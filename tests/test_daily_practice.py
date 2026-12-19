from datetime import date, datetime, timedelta
from pathlib import Path
from shutil import copyfile

from streamlit.testing.v1 import AppTest

from coach.daily_practice import allocate
from coach.ear_training import record
from coach.first_session import save_session
from coach.history import database
from coach.planner import Budget, load_plan, save_plan
from coach.priorities import Task
from coach.weekly import LOCAL_ZONE


def test_allocations_and_oldest_due() -> None:
    day = date(2026, 12, 1)
    reviews = [(day, "Cao độ"), (day-timedelta(days=1), "Tiết tấu")]
    for count in range(4):
        tasks = [Task(str(i), "", "") for i in range(count)]
        for available in range(110):
            plan = allocate(Budget(available+20, 10, 5, 5), tasks, reviews)
            total = sum(minutes for _, minutes in plan.lessons)
            assert total + plan.free + plan.review_minutes == available
            assert 0 <= plan.review_minutes <= 5 and plan.free >= 0
            assert len(plan.lessons) + bool(plan.review_minutes) <= 3
            assert plan.reviews[0][1] == "Tiết tấu"
            if tasks and available <= 10:
                assert plan.review_minutes == 0
            if tasks and available:
                assert plan.lessons[0][0] == tasks[0]


def test_profile_budget_is_a_preview(tmp_path: Path) -> None:
    path = tmp_path / "study.db"
    day = date(2026, 12, 1)
    assert load_plan(path, day)[0] == Budget()
    save_session(path, {"minutes": "18"})
    assert load_plan(path, day)[0] == Budget(18, 0, 0, 0)
    save_plan(path, day, Budget(20, 5, 0, 0), "")
    save_session(path, {"minutes": "25"})
    assert load_plan(path, day)[0] == Budget(20, 5, 0, 0)
    assert load_plan(path, day+timedelta(days=1))[0].total == 25


def test_dashboard_and_planner_allocate_same_review(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    path = tmp_path / "practice.sqlite3"
    today = datetime.now(LOCAL_ZONE).date()
    save_plan(path, today, Budget(25, 5, 0, 0), "")
    record(path, "Tiết tấu", 0, 0, 1, 0)
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved=?", ((today-timedelta(days=3)).isoformat()+" 00:00:00",))
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    for name in ("Tổng quan", "Lịch học ngày"):
        app.sidebar.radio[0].set_value(name).run()
        assert not app.exception
        assert app.button(key="planned-signal_flow")
        assert any(b.label == "Luyện Tiết tấu" for b in app.button)
    next(b for b in app.button if b.label == "Luyện Tiết tấu").click().run()
    assert app.selectbox(key="ear_topic").value == "Tiết tấu"
