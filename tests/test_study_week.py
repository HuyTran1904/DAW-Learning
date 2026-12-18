from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from shutil import copyfile

import pytest
from streamlit.testing.v1 import AppTest

from coach.ear_training import record
from coach.history import database
from coach.planner import Budget, load_plan, save_plan
from coach.review_calendar import ReviewItem
from coach.study_week import Slot, allocate_week, remaining_slots, save_week, schedule, week_slots
from coach.lesson_checks import CHECKS
from coach.weekly import record_day


START = date(2026, 12, 29)


def test_save_across_weeks_and_detect_concurrent_update(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    end = START+timedelta(days=6)
    save_plan(path, START, Budget(90, 20, 10, 10), "goal 1")
    save_plan(path, end, Budget(35, 0, 5, 10), "goal 2")
    slots = week_slots(path, START)
    save_week(path, slots, (0, 10, 15, 0, 45, 0, 5))
    assert load_plan(path, START) == (Budget(40, 20, 10, 10), "goal 1")
    assert load_plan(path, end) == (Budget(20, 0, 5, 10), "goal 2")
    updated = week_slots(path, START)
    save_plan(path, end, Budget(45, 0, 0, 0), "goal 3")
    with pytest.raises(ValueError, match="thay đổi"):
        save_week(path, updated, (22,)*7)
    assert week_slots(path, START)[:-1] == updated[:-1]
    assert load_plan(path, end)[1] == "goal 3"


def test_bad_input_leaves_all_days_unsaved(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    slots = week_slots(path, START)
    for bad in ((0,)*6, (0,)*6+(-1,), (1,)*6+(1440,), (True,)*7):
        with pytest.raises(ValueError):
            save_week(path, slots, bad)
    assert all(not s.saved for s in week_slots(path, START))


def test_capacity_prerequisites_and_waiting_time(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    save_week(path, week_slots(path, START), (0, 15, 5, 0, 4, 0, 0))
    slots = week_slots(path, START)
    quiz = ReviewItem(START, "Kiến thức", "Phách", "pulse")
    ear = ReviewItem(START+timedelta(days=2), "Luyện tai", "Swing", "groove", "Swing")
    future = ReviewItem(START+timedelta(days=3), "Hát và gõ", "Gõ", "pulse", "Gõ lại tiết tấu")
    course = ReviewItem(START+timedelta(days=5), "Giáo trình", "Bài đích", "pulse")
    plan = allocate_week(slots, [course, quiz, ear, future, course], "piano_triads", set())
    assert [(b.item, b.minutes, b.day) for b in plan.blocks[:3]] == [
        (quiz, 5, slots[1].day), (course, 10, slots[1].day), (ear, 5, slots[2].day)]
    assert plan.blocks[0].status == "Sau hạn 1 ngày"
    assert [(b.item, b.minutes) for b in plan.blocks if not b.day] == [(future, 5), (course, 5)]
    assert plan.blocks[-1].segment == "Phút 11–15/15"
    assert all(plan.used(s.day) <= s.budget.production for s in slots)
    assert "Chưa đủ thời gian" in plan.csv().decode("utf-8-sig")
    goal = allocate_week(slots, [], "piano_triads", set())
    assert goal.blocks[0].item.skill == "pulse"


def test_ear_attempt_recalculates_week_without_private_data(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    save_plan(path, START, Budget(20, 0, 0, 0), "private")
    record(path, "Swing", 0, 0, 0, 1)
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved='2026-12-29 17:00:00'")
    slots = week_slots(path, START)
    first = schedule(path, slots)
    assert first.blocks[0].day == START+timedelta(days=2)
    assert "private" not in first.csv().decode()
    record(path, "Swing", 1, 2, 1, 1)
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved='2026-12-31 05:00:00' WHERE trial=1")
    assert not schedule(path, slots).blocks


def test_week_from_month_and_persist(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    path = tmp_path/"practice.sqlite3"
    record(path, "Swing", 0, 0, 0, 1)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Tổng kết tháng").run()
    next(b for b in app.button if b.label.startswith("Xếp lịch ôn")).click().run()
    assert not app.exception and app.checkbox(key="plan-seven").value
    day = app.date_input[0].value
    app.number_input(key=f"week-{day}-0-0").set_value(12).run()
    next(b for b in app.button if b.label.startswith("Lưu quỹ Production")).click().run()
    assert not app.exception and load_plan(path, day)[0].production == 12
    assert app.number_input[0].value == load_plan(path, day)[0].total
    assert all(s.saved for s in week_slots(path, day))


def test_calendar_uses_local_days_and_folds_vietnamese(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    save_week(path, week_slots(path, START), (0, 0, 10, 0, 0, 0, 0))
    slots = week_slots(path, START)
    items = [ReviewItem(START, "Luyện tai", name, "sound_design", name)
             for name in ("Lọc thông thấp", "Dạng sóng synth", "Attack của synth")]
    stamp = datetime(2026, 12, 29, 6, tzinfo=timezone(timedelta(hours=7)))
    data = allocate_week(slots, items, "", set()).calendar(stamp)
    assert all(len(line) <= 75 and line.decode() for line in data.splitlines())
    plain = data.decode().replace("\r\n ", "")
    assert plain.count("BEGIN:VEVENT") == 1 and "DTSTAMP:20261228T230000Z" in plain
    assert "DTSTART;VALUE=DATE:20261231" in plain and "DTEND;VALUE=DATE:20270101" in plain
    assert "Dạng sóng synth" in plain and "Attack của synth" not in plain
    with pytest.raises(ValueError):
        allocate_week(slots, [], "", set()).calendar(stamp)


def test_every_lesson_preserves_requested_minutes_and_offsets() -> None:
    for caps in ((10, 5, 10, 5, 0, 0, 0), (60,)*7, (13, 14, 0, 1, 4, 5, 2), (0,)*7):
        slots = tuple(Slot(START+timedelta(days=i), Budget(n, 0, 0, 0), True)
                      for i, n in enumerate(caps))
        for skill, check in CHECKS.items():
            item = ReviewItem(START, "Giáo trình", "Bài", skill)
            plan = allocate_week(slots, [item, item], "", set())
            offset = 0
            for block in plan.blocks:
                assert block.offset == offset
                if block.day is not None:
                    assert 0 < block.minutes <= 25
                    assert block.minutes >= 10 or offset+block.minutes == check.minutes
                offset += block.minutes
            assert offset == check.minutes
            assert all(plan.used(slot.day) <= slot.capacity for slot in slots)


def test_rolling_plan_closes_past_and_keeps_budget_and_privacy(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    save_week(path, week_slots(path, START), (20, 20, 5, 0, 0, 0, 0))
    today = START+timedelta(days=1)
    record_day(path, today, 10, "private note")
    record_day(path, today+timedelta(days=1), 5, "future")
    source = week_slots(path, START)
    slots = remaining_slots(path, source, today)
    assert [s.capacity for s in slots] == [0, 10, 5, 0, 0, 0, 0]
    item = ReviewItem(today, "Giáo trình", "Phách", "pulse")
    plan = allocate_week(slots, [item], "", set())
    assert [b.segment for b in plan.blocks] == ["Phút 1–10/15", "Phút 11–15/15"]
    assert plan.blocks[1].status == "Sau hạn 1 ngày"
    csv = plan.csv().decode("utf-8-sig")
    assert "Đã qua" in csv and "Phút 11–15/15" in csv and "private" not in csv
    ics = plan.calendar(datetime(2026, 12, 30, tzinfo=timezone.utc)).decode().replace("\r\n ", "")
    assert "Phút 11–15/15" in ics and "20261229" not in ics and "private" not in ics
    assert week_slots(path, START) == source
    record_day(path, today, 25, "")
    assert remaining_slots(path, source, today)[1].capacity == 0
