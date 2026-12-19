from datetime import date, timedelta
from pathlib import Path
from shutil import copyfile

import pytest
from streamlit.testing.v1 import AppTest

from coach.planner import Budget, load_plan, practice_blocks, save_plan
from coach.priorities import Task


def test_allocations_stay_within_budget():
    tasks = [Task(str(i), "practice", "reason") for i in range(4)]
    for minutes in range(110):
        blocks = practice_blocks(Budget(minutes + 20, 10, 5, 5), tasks)
        assert [t for t, _ in blocks] == tasks[:len(blocks)]
        assert len(blocks) <= 3 and sum(m for _, m in blocks) <= minutes
        assert all(0 < m <= 25 for _, m in blocks)
        if 0 < minutes < 10:
            assert blocks == [(tasks[0], minutes)]
    assert practice_blocks(Budget(), []) == []


def test_weekly_goal_and_daily_budget_are_independent(tmp_path):
    path = tmp_path / "store.sqlite3"
    sunday = date(2026, 12, 13)
    original = Budget(75, 25, 15, 5)
    save_plan(path, sunday, original, "Record a verse")
    assert load_plan(path, sunday - timedelta(days=1)) == (Budget(), "Record a verse")
    assert load_plan(path, sunday + timedelta(days=1)) == (Budget(), "")
    with pytest.raises(ValueError):
        save_plan(path, sunday, Budget(10, 20, 0, 0), "Invalid edit")
    assert load_plan(path, sunday) == (original, "Record a verse")


def test_planner_reopens_saved_day(tmp_path):
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    def open_day():
        app = AppTest.from_file(str(entry), default_timeout=20).run()
        app.radio[0].set_value("Lịch học ngày").run()
        return app
    app = open_day()
    app.number_input[0].set_value(90)
    app.number_input[1].set_value(30)
    app.text_input[0].set_value("Record piano")
    app.button[0].click().run()
    assert app.success and not app.exception
    reopened = open_day()
    assert reopened.text_input[0].value == "Record piano"
    assert reopened.subheader[0].value == "Music Production · 45 phút"


def test_selected_day_changes_priority_before_and_after_deadline(tmp_path):
    from coach.course import import_course
    from coach.history import database

    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    path = tmp_path / "practice.sqlite3"
    import_course(path, "lesson,skill,resource,due\nTriads,piano_triads,,2027-02-10")
    with database(path) as conn:
        conn.execute("""INSERT INTO versions(project,version,metrics)
                        VALUES('Solo','V1','{"Sample peak (dBFS)":null}')""")
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.radio[0].set_value("Lịch học ngày").run()
    for day, expected, first_reason in [
        (date(2027, 2, 2), "Còn 8 ngày", "Solo"),
        (date(2027, 2, 3), "Còn 7 ngày", "2027-02-10"),
        (date(2027, 2, 10), "Đến hạn trong ngày học này", "2027-02-10"),
        (date(2027, 2, 12), "Đã quá hạn 2 ngày", "2027-02-10"),
    ]:
        app.date_input[0].set_value(day).run()
        assert not app.exception
        reasons = [c.value for c in app.caption if "2027-02-10" in c.value or "Solo" in c.value]
        assert first_reason in reasons[0]
        assert any(expected in reason for reason in reasons)
