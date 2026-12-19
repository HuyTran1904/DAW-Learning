from datetime import date, datetime, timezone
from pathlib import Path
from shutil import copyfile

import pytest
from streamlit.testing.v1 import AppTest

from coach import history
from coach.planner import Budget, save_plan
from coach.portfolio import Profile, catalog, delete_profile, save_profile
from coach.weekly import record_day, week


def snapshot(path, project, version, timestamp):
    with history.database(path) as conn:
        conn.execute("INSERT INTO versions(project,version,saved,metrics) VALUES(?,?,?,?)",
                     (project, version, timestamp, '{"Rail hits (samples)":0}'))


def test_legacy_catalog_and_independent_lifetimes(tmp_path):
    path = tmp_path / "practice.sqlite3"
    snapshot(path, "Demo", "V1", "2026-12-10 04:00:00")
    assert catalog(path) == {"Demo": None}
    profile = Profile(kind="Mixing Exercise", bpm=88.5, reflection="Compare vocal level")
    save_profile(path, "Demo", profile)
    with pytest.raises(ValueError):
        save_profile(path, "Demo", Profile(bpm=-1))
    assert catalog(path)["Demo"] == profile
    delete_profile(path, "Demo")
    assert len(history.versions(path, "Demo")) == 1
    save_profile(path, "Demo", profile)
    history.delete(path, history.versions(path, "Demo")[0]["id"])
    assert catalog(path)["Demo"] == profile


def test_week_dates_actuals_and_utc_boundaries(tmp_path):
    path = tmp_path / "practice.sqlite3"
    monday = date(2026, 12, 7)
    save_plan(path, monday, Budget(60, 10, 10, 10), "Review bass")
    record_day(path, monday, 0, "Rest day")
    times = ["2026-12-06 16:59:59", "2026-12-06 17:00:00", "2026-12-13 16:59:59", "2026-12-13 17:00:00"]
    for index, timestamp in enumerate(times):
        snapshot(path, "Demo", str(index), timestamp)
    days = week(path, monday)
    assert len(days) == 7 and days[0].budget.production == 30
    assert days[0].actual == 0 and days[1].actual is None and days[1].budget is None
    assert [v for d in days for _, v in d.exports] == ["1", "2"]
    assert days[-1].exports == (("Demo", "2"),)
    with pytest.raises(ValueError):
        record_day(path, monday, -5, "")
    record_day(path, monday, None, "")
    assert week(path, monday)[0].actual is None


def test_portfolio_dashboard_weekly_navigation(tmp_path):
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    path = tmp_path / "practice.sqlite3"
    snapshot(path, "Piano Demo", "V1", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"))
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.radio[0].set_value("Portfolio").run()
    app.selectbox[2].set_value("Cần sửa")
    app.text_area[-1].set_value("Check chorus balance")
    app.button[0].click().run()
    assert app.success and not app.exception
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.radio[0].set_value("Tổng quan").run()
    assert any("Check chorus balance" in item.value for item in app.markdown)
    next(button for button in app.button if button.label == "Xem tổng kết tuần").click().run()
    assert app.title[0].value == "Tổng kết tuần"
    app.number_input[0].set_value(35)
    app.text_area[0].set_value("Revised chorus")
    app.button[0].click().run()
    assert app.success and not app.exception
    assert app.metric[1].value == "35 phút" and app.metric[2].value == "1"
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.radio[0].set_value("Tổng kết tuần").run()
    assert app.text_area[0].value == "Revised chorus"
