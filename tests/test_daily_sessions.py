from datetime import date, datetime, timedelta
from pathlib import Path
from shutil import copyfile

import pytest
from streamlit.testing.v1 import AppTest

from coach.daily_practice import daily_practice
from coach.ear_training import record
from coach.history import database
from coach.mentor import mentor_day, practice_for
from coach.planner import Budget, load_plan, save_plan
from coach.lesson_checks import DAY_SCHEMA, REVISION
from coach.weekly import LOCAL_ZONE, add_minutes, logged_minutes, record_day, week
from coach.weekly_goals import Targets, save


DAY = date(2026, 12, 18)


def test_append_is_atomic_and_keeps_notes(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    assert add_minutes(path, DAY, 10, None) == 10
    with pytest.raises(ValueError, match="thay đổi"):
        add_minutes(path, DAY, 10, None)
    record_day(path, DAY, 10, "private")
    assert add_minutes(path, DAY, 20, 10) == 30
    for value in (0, -1, True, None, 1411):
        with pytest.raises(ValueError):
            add_minutes(path, DAY, value, 30)
    row = week(path, DAY)[DAY.weekday()]
    assert (row.note, row.actual) == ("private", 30)
    assert logged_minutes(path, DAY+timedelta(days=1)) is None


def test_measured_remaining_budget_and_goal_lifecycle(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    budget = Budget(60, 10, 15, 5)
    save_plan(path, DAY, budget, "keep")
    save(path, DAY, Targets(90, 4, 2, 2, 2), Targets())
    record_day(path, DAY, 12, "")
    context = mentor_day(path, DAY)
    plan = context.plan
    assert context.available == plan.remaining == 18
    assert plan.review_minutes == 5 and plan.listening and not plan.reviews
    assert plan.quiz_goal and plan.export_goal
    assert sum(m for _, m in plan.lessons)+plan.free == 13
    record(path, "Cao độ", 0, 0, 1, 0)
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved='2026-12-17 17:00:00'")
        conn.execute(DAY_SCHEMA)
        conn.execute("INSERT INTO quiz_days VALUES(?,?,?,1,0)", ("pulse", REVISION, DAY.isoformat()))
        conn.execute("INSERT INTO versions(project,version,saved,metrics) VALUES('Demo','A','2026-12-18 00:00:00','{}')")
    plan = daily_practice(path, DAY, budget)
    assert not plan.listening and not plan.quiz_goal and not plan.export_goal
    add_minutes(path, DAY, 20, 12)
    done = mentor_day(path, DAY)
    assert done.available == 0 and not done.plan.lessons and not done.plan.review_minutes
    assert practice_for(path, DAY, "pulse").minutes == 0
    assert load_plan(path, DAY) == (budget, "keep")


def test_ear_due_precedes_goal_and_small_budgets(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    save(path, DAY, Targets(ear=4), Targets())
    record(path, "Tiết tấu", 0, 0, 1, 0)
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved='2026-12-10 00:00:00'")
    for total in (0, 1, 4, 5, 6, 10, 25, 75, 120):
        plan = daily_practice(path, DAY, Budget(total, 0, 0, 0))
        assert plan.remaining == total
        assert not plan.listening and plan.reviews[0][1] == "Tiết tấu"
        if total >= 5:
            assert plan.review_minutes == 5


def test_mentor_quick_log_and_followup(tmp_path: Path) -> None:
    today = datetime.now(LOCAL_ZONE).date()
    path = tmp_path/"practice.sqlite3"
    save_plan(path, today, Budget(20, 0, 0, 0), "keep")
    save(path, today, Targets(30, 1, 1, 1, 1), Targets())
    record_day(path, today, 2, "private")
    app = AppTest.from_file(str(copyfile("app.py", tmp_path/"app.py")), default_timeout=15).run()
    app.radio(key="page").set_value("Gia sư sản xuất nhạc").run()
    next(r for r in app.radio if r.label == "Nội dung buổi học").set_value("Luyện theo lịch hôm nay").run()
    assert not app.exception and app.button(key="mentor-ear")
    def append(value: int) -> None:
        next(n for n in app.number_input if n.label == "Số phút vừa học thêm").set_value(value)
        next(b for b in app.button if b.label == "Cộng vào nhật ký hôm nay").click().run()
        assert not app.exception
    append(8)
    assert logged_minutes(path, today) == 10 and app.success
    record_day(path, today, 11, "revised")
    append(8)
    assert logged_minutes(path, today) == 11 and app.warning
    append(9)
    assert not app.get("audio") and logged_minutes(path, today) == 20
    app.radio(key="page").set_value("Tổng quan").run()
    assert any("còn 0 phút" in c.value for c in app.caption)
    next(b for b in app.button if b.label == "Xem và sửa nhật ký hôm nay").click().run()
    assert app.number_input[0].value == 20 and app.text_area[0].value == "revised"
