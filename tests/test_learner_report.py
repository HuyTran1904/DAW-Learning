from dataclasses import asdict
from datetime import date, timedelta
import json
from pathlib import Path
from shutil import copyfile

import pytest
from streamlit.testing.v1 import AppTest

from coach import assessments, history
from coach.curriculum import BY_ID
from coach.ear_training import record
from coach.imitation import TAPS
from coach.learner_report import AREAS, learner_report
from coach.lesson_checks import CHECKS, save_response
from coach.progress import LessonProgress, save_progress
from coach.weekly import record_day


DAY = date(2026, 12, 17)


def test_all_lessons_count_once_and_evidence_can_be_revoked(tmp_path: Path) -> None:
    keys = [key for group in AREAS.values() for key in group]
    assert len(keys) == len(set(keys)) and set(keys) == BY_ID.keys()
    path = tmp_path/"study.db"
    save_progress(path, "pulse", LessonProgress(True,True,True, evidence="private note"))
    save_response(path, "pulse", CHECKS["pulse"].alternative)
    theory = learner_report(path, DAY, 7).areas[0]
    assert theory.practiced == theory.studied == theory.answered == 1
    assert theory.revisit == theory.awaiting_review == ("pulse",)
    assert theory.correct == theory.confirmed == 0
    save_response(path, "pulse", CHECKS["pulse"].answer)
    with history.database(path) as conn:
        conn.executemany("INSERT INTO versions(project,version,metrics) VALUES('Private song',?,'{}')",
                         [("A",),("B",)])
    level = assessments.RATINGS[-1]
    for take in (1,2):
        assessments.save(path, "pulse", take, level, level, "private review")
        row = learner_report(path, DAY, 7).areas[0]
        assert row.independent == row.reviewed == row.correct == 1
        assert row.confirmed == 0 and not row.awaiting_review and not row.revisit
    assessments.confirm_mastery(path, "pulse", 1, 2, "private rationale")
    report = learner_report(path, DAY, 28)
    assert report.areas[0].confirmed == 1
    assert "private" not in json.dumps(asdict(report)).lower()
    history.delete(path, 1)
    assert learner_report(path, DAY, 7).areas[0].confirmed == 0


def test_periods_count_only_recorded_days_and_use_local_midnight(tmp_path: Path) -> None:
    path = tmp_path/"study.db"
    record_day(path, DAY, 0, "")
    record_day(path, DAY-timedelta(days=6), 12, "")
    record_day(path, DAY-timedelta(days=7), 20, "")
    record_day(path, DAY+timedelta(days=1), 50, "")
    for i, timestamp in enumerate(("2026-12-10 16:59:59", "2026-12-10 17:00:00",
                                   "2026-12-17 16:59:59", "2026-12-17 17:00:00")):
        record(path, TAPS if i==2 else "Cao độ", i, 0, int(i==2), 1)
        with history.database(path) as conn:
            conn.execute("UPDATE ear_attempts SET saved=? WHERE trial=?", (timestamp,i))
    short = learner_report(path, DAY, 7)
    assert (short.logged, short.active, short.minutes) == (2,1,12)
    assert short.listening == [("Cao độ",1,0)] and short.imitation == [(TAPS,1,1)]
    long = learner_report(path, DAY, 28)
    assert long.minutes == 32 and long.listening == [("Cao độ",2,0)]
    with pytest.raises(ValueError):
        learner_report(path, DAY, 0)


def test_report_opens_lesson_and_ear_history(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    path = tmp_path/"practice.sqlite3"
    save_response(path, "pulse", CHECKS["pulse"].alternative)
    save_progress(path, "keys", LessonProgress(True,True))
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    app.radio(key="page").set_value("Bài tập và tiến độ").run()
    for stage, skill in (("Câu hỏi cần ôn", "pulse"), ("Đã thực hành, chưa có đánh giá", "keys")):
        app.selectbox[0].set_value(stage).run()
        assert list(app.dataframe[0].value["Kỹ năng"]) == [BY_ID[skill].title]
    app.radio(key="page").set_value("Tổng quan").run()
    next(b for b in app.button if b.label=="Xem hồ sơ học tập").click().run()
    assert not app.exception and app.metric[1].value == "—"
    assert len(app.dataframe[0].value) == 8
    record(path,"Cao độ",0,0,1,1)
    app.radio(key="profile_days").set_value(28).run()
    assert app.metric[0].value == "0/28"
    next(b for b in app.button if b.label=="Mở lịch sử luyện tai").click().run()
    assert app.selectbox(key="ear_topic").value == "Cao độ"
    app.radio(key="page").set_value("Bài tập và tiến độ").run()
    app.radio(key="practice_view").set_value("Hồ sơ học tập").run()
    next(b for b in app.button if b.label=="Mở bài cần xem lại").click().run()
    assert app.selectbox(key="selected_skill").value == "pulse" and not app.exception


def test_first_ear_attempts_use_local_days_and_prior_same_level(tmp_path: Path) -> None:
    from coach.ear_training import SCHEMA
    from coach.learner_report import EarPeriod

    path = tmp_path/"first.db"
    with history.database(path) as conn:
        conn.execute(SCHEMA)
        conn.executemany("INSERT INTO ear_attempts VALUES(?,?,?,?,1,?)", [
            ("Cao độ", 0, 0, 0, "2026-12-10 16:59:59"),
            ("Cao độ", 1, 0, 1, "2026-12-10 17:00:00"),
            ("Cao độ", 2, 0, 0, "2026-12-12 03:00:00"),
            ("Cao độ", 3, 0, 1, "2026-12-12 03:00:00"),
            ("Cao độ", 4, 1, 1, "2026-12-12 04:00:00"),
            ("Cao độ", 5, 0, 0, "2026-12-17 16:59:59"),
            ("Cao độ", 6, 0, 1, "2026-12-17 17:00:00"),
            (TAPS, 0, 1, 0, "2026-10-10 00:00:00"),
            (TAPS, 1, 1, 1, "2026-12-14 00:00:00"),
        ])
    short = learner_report(path, DAY, 7)
    assert short.ear_days == [
        EarPeriod("Cao độ", 1, 3, 1, 1, 0, 2, 1),
        EarPeriod("Cao độ", 2, 1, 1, 0, 0, 0, 0),
        EarPeriod(TAPS, 2, 1, 1, 0, 0, 1, 1)]
    assert learner_report(path, DAY, 28).ear_days[0] == EarPeriod("Cao độ", 1, 4, 1, 0, 0, 2, 1)
