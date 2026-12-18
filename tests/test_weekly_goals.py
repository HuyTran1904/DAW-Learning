from datetime import date, timedelta
from pathlib import Path
from shutil import copyfile

import pytest
from streamlit.testing.v1 import AppTest

from coach.ear_training import record
from coach.history import database
from coach.lesson_checks import DAY_SCHEMA, REVISION
from coach.planner import Budget, load_plan, save_plan
from coach.restore import restore
from coach.settings_ui import checked_backup
from coach.weekly import record_day
from coach.weekly_goals import Targets, history, load, preview, review, save, summary_csv

MON = date(2026, 12, 28)
WED = MON + timedelta(days=2)


def test_distinct_days_midnight_and_current_week(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    save(path, MON, Targets(100, 3, 3, 3, 3), Targets())
    record_day(path, MON, 30, "private notes")
    record_day(path, WED, 0, "")
    record_day(path, WED+timedelta(days=1), 60, "future")
    with database(path) as conn:
        conn.execute(DAY_SCHEMA)
        for i, (stamp, version) in enumerate([("2026-12-28", REVISION), ("2026-12-29", REVISION-1),
                                               ("2026-12-31", REVISION)]):
            conn.execute("INSERT INTO quiz_days VALUES(?,?,?,0,1)", ("pulse", version, stamp))
    for i, stamp in enumerate(("2026-12-27 16:59:59", "2026-12-27 17:00:00", "2026-12-28 16:59:59",
                               "2026-12-29 17:00:00", "2026-12-30 17:00:00")):
        record(path, "Cao độ", i, 0, 0, 0)
        with database(path) as conn:
            conn.execute("UPDATE ear_attempts SET saved=? WHERE trial=?", (stamp, i))
            conn.execute("INSERT INTO versions(project,version,saved,metrics) VALUES('private',?,?,'{}')", (str(i), stamp))
    result = review(path, WED, WED)
    assert [m.recorded for m in result.measures] == [30, 1, 2, 1, 2]
    assert [m.available for m in result.measures] == [0, 0, 4, 5, 4]
    assert result.days[2].logged == 0 and result.days[3].logged is None
    assert result.measures[0].shortfall == 70
    assert load(path, date(2027, 1, 3)) == result.target
    assert load(path, date(2027, 1, 4)) == Targets()
    assert "private" not in summary_csv(history(path, WED, WED)).decode("utf-8-sig")


def test_minutes_are_distributed_within_saved_caps_only(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    budget = Budget(90, 20, 20, 10)
    for i in range(5):
        save_plan(path, MON+timedelta(days=i), budget, "private")
    record_day(path, WED, 35, "")
    save(path, MON, Targets(100, 3), Targets())
    row = review(path, WED, WED)
    assert list(row.suggested().values()) == [5, 30, 30, 0, 0]
    assert [m.available for m in row.measures] == [85, 2]
    save(path, WED, Targets(200, 4), row.target)
    row = review(path, WED, WED)
    assert sum(row.suggested().values()) == 85
    assert [m.shortfall for m in row.measures] == [80, 1]
    assert not review(path, WED, MON+timedelta(days=7)).suggested()
    assert load_plan(path, MON) == (budget, "private")
    assert list(history(path, MON+timedelta(weeks=8), WED)) == []


def test_validation_conflicts_backup_restore_and_clear(tmp_path: Path) -> None:
    path, source, target = (tmp_path/name for name in ("db", "backup", "target"))
    with database(path):
        pass
    assert checked_backup(path)[1]["Tuần có chỉ tiêu"] == 0
    for bad in (Targets(-1), Targets(10081), Targets(active=True), Targets(quiz=8)):
        with pytest.raises(ValueError):
            save(path, MON, bad, Targets())
    goal = Targets(120, 2)
    save(path, WED, goal, Targets())
    with pytest.raises(ValueError, match="thay đổi"):
        save(path, MON, Targets(30), Targets())
    raw, counts = checked_backup(path)
    assert counts["Tuần có chỉ tiêu"] == 1
    source.write_bytes(raw)
    restore(source, target)
    assert load(target, MON) == goal
    with database(source) as conn:
        conn.execute("UPDATE weekly_targets SET monday='2026-12-29'")
    with pytest.raises(ValueError):
        restore(source, target)
    assert load(target, MON) == goal
    save(target, MON, Targets(), goal)
    assert not history(target, MON, MON)


def test_edit_copy_navigate_and_clear(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile("app.py", entry)
    path = tmp_path/"practice.sqlite3"
    app = AppTest.from_file(str(entry), default_timeout=10).run()
    def click(label: str) -> None:
        next(b for b in app.button if b.label == label).click().run()
        assert not app.exception

    app.radio[0].set_value("Tổng kết tuần").run()
    app.date_input[0].set_value(WED).run()
    next(n for n in app.number_input if n.label == "Phút Production").set_value(75)
    next(n for n in app.number_input if n.label == "Ngày thực học").set_value(3)
    click("Lưu chỉ tiêu tuần")
    assert load(path, MON) == Targets(75, 3)
    assert app.get("download_button")
    day = date(2027, 1, 2)
    next(s for s in app.selectbox if s.label == "Ngày cần đối chiếu").set_value(day).run()
    click("Mở nhật ký ngày")
    assert app.date_input[0].value == day
    click("Điều chỉnh quỹ ngày")
    assert app.date_input[0].value == day
    click("Xem và chỉnh chỉ tiêu")
    assert app.date_input[0].value == day
    next_week = WED+timedelta(days=7)
    app.date_input[0].set_value(next_week).run()
    next(c for c in app.checkbox if "làm mẫu" in c.label).check().run()
    assert load(path, next_week) == Targets()
    click("Lưu chỉ tiêu tuần")
    assert load(path, next_week) == Targets(75, 3)
    for n in app.number_input[1:]:
        n.set_value(0)
    click("Lưu chỉ tiêu tuần")
    assert load(path, next_week) == Targets() and load(path, WED) == Targets(75, 3)
    app.radio[0].set_value("Tổng kết tháng").run()
    app.date_input[0].set_value(WED).run()
    click("Xem tuần đã chọn")
    assert app.date_input[0].value == MON


def test_editor_does_not_overwrite_newer_values(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    app = AppTest.from_string(
        f"from pathlib import Path\nfrom datetime import date\nfrom coach.weekly_goals_ui import editor\n"
        f"editor(Path({str(path)!r}), date(2026,12,28), date(2026,12,30))").run()
    save(path, WED, Targets(50), Targets())
    app.number_input[0].set_value(60)
    app.button[0].click().run()
    assert app.warning and not app.exception and load(path, WED) == Targets(50)
    next(b for b in app.button if b.label == "Nạp lại chỉ tiêu").click().run()
    assert app.number_input[0].value == 50


def test_draft_spans_two_weeks_without_changing_saved_minutes(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    next_week = MON + timedelta(days=7)
    for day in (MON, next_week):
        save(path, day, Targets(120, 4), Targets())
    save_plan(path, WED, Budget(60, 10, 10, 10), "keep")
    save_plan(path, next_week+timedelta(days=4), Budget(50, 0, 0, 0), "later")
    record_day(path, WED, 10, "")
    draft = {WED+timedelta(days=i): 20 for i in range(7)}
    first, second = preview(path, draft, WED)
    assert [m.available for m in first.measures] == [90, 4]
    assert [m.shortfall for m in first.measures] == [20, 0]
    assert [m.available for m in second.measures] == [90, 3]
    assert [m.shortfall for m in second.measures] == [30, 1]
    assert load_plan(path, WED) == (Budget(60, 10, 10, 10), "keep")
    assert not preview(path, draft, next_week+timedelta(days=7))
    with pytest.raises(ValueError):
        preview(path, {WED: True}, WED)
