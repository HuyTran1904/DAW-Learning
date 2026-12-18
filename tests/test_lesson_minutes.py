from datetime import date, datetime, timedelta
from pathlib import Path
from shutil import copyfile

import pytest
from streamlit.testing.v1 import AppTest

from coach.first_session import save_session
from coach.daily_practice import daily_practice
from coach.mentor import mentor_day, practice_for
from coach.planner import Budget, save_plan
from coach.lesson_checks import CHECKS, save_response
from coach.history import database
from coach.progress import load_progress
from coach.restore import restore
from coach.review_calendar import ReviewItem
from coach.settings_ui import checked_backup
from coach.study_week import allocate_week, remaining_slots, schedule, week_slots
from coach.weekly import LOCAL_ZONE, add_minutes, assign, assigned, recent_minutes, record_day, week

DAY = date(2027, 1, 2)


def test_assign_reassign_and_bound_daily_total(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    record_day(path, DAY, 15, "private")
    assign(path, DAY, "pulse", 10, {}, 15)
    with pytest.raises(ValueError, match="thay đổi"):
        assign(path, DAY, "pulse", 5, {}, 15)
    with pytest.raises(ValueError, match="vượt"):
        assign(path, DAY, "signal_flow", 6, {"pulse": 10}, 15)
    add_minutes(path, DAY, 2, 15, skill="pulse")
    assert assigned(path, DAY) == {"pulse": 12}
    assert week(path, DAY)[DAY.weekday()].note == "private"
    for value in (11, None):
        with pytest.raises(ValueError, match="gắn"):
            record_day(path, DAY, value, "")
    record_day(path, DAY, 12, "revised")
    assert assigned(path, DAY) == {"pulse": 12}
    assign(path, DAY, "pulse", 0, {"pulse": 12}, 12)
    assert week(path, DAY)[DAY.weekday()].actual == 12
    record_day(path, DAY, None, "")
    assert not assigned(path, DAY)


def test_rolling_credit_is_explicit_bounded_and_never_marks_skill(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    save_session(path, {"target":"piano_triads"})
    for delta, n in [(-7, 20), (-6, 3), (0, 7), (1, 40)]:
        add_minutes(path, DAY+timedelta(days=delta), n, None, skill="pulse")
    add_minutes(path, DAY, 4, 7)
    assert recent_minutes(path, DAY) == {"pulse": 10}
    slots = remaining_slots(path, week_slots(path, DAY), DAY)
    assert slots[0].capacity == 34
    plan = schedule(path, slots, as_of=DAY)
    assert plan.credited == (("pulse", 10),)
    assert [(b.minutes, b.segment) for b in plan.blocks] == [(5, "Phút 11–15/15")]
    assert schedule(path, slots).blocks[0].minutes == 15
    add_minutes(path, DAY, 9, 11, skill="pulse")
    done = schedule(path, slots, as_of=DAY)
    assert done.credited == (("pulse", 15),) and not done.blocks
    assert not load_progress(path)
    items = [ReviewItem(DAY, category, "Phách", "pulse") for category in ("Kiến thức", "Thực hành")]
    checks = allocate_week(slots, items, "", set(), practiced={"pulse": 100})
    assert [b.minutes for b in checks.blocks] == [5, 15]


def test_restore_lesson_minutes_rejects_inconsistent_totals(tmp_path: Path) -> None:
    path, backup, dest = [tmp_path/name for name in ("db", "copy", "new")]
    add_minutes(path, DAY, 7, None, skill="pulse")
    raw, counts = checked_backup(path)
    assert counts["Bài có ghi phút theo ngày"] == 1
    backup.write_bytes(raw)
    restore(backup, dest)
    assert assigned(dest, DAY) == {"pulse": 7}
    with database(backup) as conn:
        conn.execute("UPDATE lesson_minutes SET minutes=8")
    with pytest.raises(ValueError, match="vượt"):
        restore(backup, dest)
    assert assigned(dest, DAY) == {"pulse": 7}
    with pytest.raises(ValueError):
        add_minutes(dest, DAY, 1, 7, skill="unknown")
    assert week(dest, DAY)[DAY.weekday()].actual == 7


def test_log_edit_and_resume_in_week_editor(tmp_path: Path) -> None:
    today = datetime.now(LOCAL_ZONE).date()
    path = tmp_path/"practice.sqlite3"
    save_session(path, {"target":"piano_triads"})
    app = AppTest.from_file(str(copyfile("app.py", tmp_path/"app.py")), default_timeout=15).run()
    app.radio(key="page").set_value("Tổng quan").run()
    next(s for s in app.selectbox if s.label=="Bài vừa học (tùy chọn)").set_value("pulse")
    next(n for n in app.number_input if n.label=="Số phút vừa học thêm").set_value(10)
    next(b for b in app.button if b.label=="Cộng vào nhật ký hôm nay").click().run()
    assert not app.exception and assigned(path, today) == {"pulse": 10}
    app.radio(key="page").set_value("Lịch học ngày").run()
    app.checkbox(key="plan-seven").check().run()
    assert not app.exception and any("Phút 11–15/15" in str(s.options) for s in app.selectbox)
    app.checkbox(key="week-remaining").uncheck().run()
    assert not any("Phút 11–15/15" in str(s.options) for s in app.selectbox)
    app.radio(key="page").set_value("Tổng kết tuần").run()
    next(s for s in app.selectbox if s.label=="Bài cần phân bổ").set_value("pulse").run()
    next(n for n in app.number_input if n.label=="Tổng phút của bài trong ngày").set_value(6)
    next(b for b in app.button if b.label=="Lưu phân bổ theo bài").click().run()
    assert not app.exception and assigned(path, today) == {"pulse": 6}
    assert app.number_input[0].value == 10


def test_resume_reallocates_minutes_without_skipping_prerequisites(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    save_session(path, {"target": "piano_triads"})
    save_plan(path, DAY, Budget(25, 0, 0, 0), "")
    add_minutes(path, DAY, 10, None, skill="pulse")
    plan = mentor_day(path, DAY).plan
    assert plan.remaining == 15 and plan.lessons[0][0].skill == "pulse"
    assert [minutes for _, minutes in plan.lessons] == [5, 10]
    assert all(t.skill != "piano_triads" for t, _ in plan.lessons)
    resumed = practice_for(path, DAY, "piano_triads")
    assert resumed.minutes == 5 and "phút 11" in resumed.action
    add_minutes(path, DAY, 5, 10, skill="pulse")
    finished = mentor_day(path, DAY).plan
    assert [task.skill for task in finished.ready] == ["pulse"]
    assert all(t.skill not in ("pulse", "piano_triads") for t, _ in finished.lessons)
    assert practice_for(path, DAY, "pulse").ready and not load_progress(path)
    later = mentor_day(path, DAY+timedelta(days=7)).plan
    assert not later.ready and later.lessons[0][0].skill == "pulse"


@pytest.mark.parametrize("correct", [False, True])
def test_credit_cannot_cancel_incorrect_or_due_quiz(tmp_path: Path, correct: bool) -> None:
    path = tmp_path/"study.db"
    add_minutes(path, DAY, 15, None, skill="pulse")
    check = CHECKS["pulse"]
    save_response(path, "pulse", check.answer if correct else check.alternative,
                  day=DAY-timedelta(days=5) if correct else DAY)
    plan = daily_practice(path, DAY, Budget(25, 0, 0, 0))
    assert not plan.ready and plan.remaining == 10
    task, minutes = plan.lessons[0]
    assert task.skill == "pulse" and not task.credited and minutes == 10


def test_check_button_does_not_confirm_mastery(tmp_path: Path) -> None:
    today = datetime.now(LOCAL_ZONE).date()
    path = tmp_path/"practice.sqlite3"
    add_minutes(path, today, 20, None, skill="pulse")
    app = AppTest.from_file(str(copyfile("app.py", tmp_path/"app.py")), default_timeout=15).run()
    app.radio(key="page").set_value("Tổng quan").run()
    app.button(key="verify-time-pulse").click().run()
    assert not app.exception and app.selectbox(key="selected_skill").value == "pulse"
    assert not load_progress(path)
