from datetime import date
from pathlib import Path
from shutil import copyfile

from streamlit.testing.v1 import AppTest

from coach.ear_training import listening_totals, record
from coach.history import database
from coach.planner import Budget, save_plan
from coach.weekly import month, record_day


def test_leap_month_and_vietnamese_midnight(tmp_path: Path) -> None:
    path = tmp_path / "study.db"
    stamps = ["2024-01-31 16:59:59", "2024-01-31 17:00:00", "2024-02-29 16:59:59", "2024-02-29 17:00:00"]
    for i, stamp in enumerate(stamps):
        record(path, "Cao độ", i, 0, i % 2, 1)
        with database(path) as conn:
            conn.execute("UPDATE ear_attempts SET saved=? WHERE trial=?", (stamp, i))
            conn.execute("INSERT INTO versions(project,version,saved,metrics) VALUES('Demo',?,?, '{}')",
                         (str(i), stamp))
    day = date(2024, 2, 29)
    save_plan(path, day, Budget(30, 5, 0, 0), "Ôn")
    record_day(path, day, 0, "Nghỉ")
    days = month(path, day)
    assert len(days) == 29
    assert days[0].exports == (("Demo", "1"),)
    assert days[-1].exports == (("Demo", "2"),)
    assert days[-1].actual == 0 and days[-2].actual is None
    assert days[-1].budget.production == 25
    assert listening_totals(path, date(2024, 2, 1), date(2024, 3, 1)) == [("Cao độ", 2, 1)]


def test_monthly_report_navigation(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    path = tmp_path / "practice.sqlite3"
    day = date(2026, 12, 31)
    record_day(path, day, 35, "Sửa gain")
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Tổng quan").run()
    next(b for b in app.button if b.label == "Xem tổng kết tháng").click().run()
    app.date_input[0].set_value(day).run()
    assert not app.exception and app.metric[1].value == "35 phút"
    assert app.dataframe[0].value.iloc[0]["Nhật ký"] == "Sửa gain"
    app.date_input[0].set_value(date(2027, 1, 1)).run()
    assert app.info and not app.metric
