from dataclasses import asdict
from datetime import date
import json
from pathlib import Path
from shutil import copyfile

import pytest
from streamlit.testing.v1 import AppTest

from coach import assessments as rubric
from coach.history import database
from coach.learner_report import learner_report
from coach.daily_practice import daily_practice
from coach.planner import Budget
from coach.study_week import schedule, week_slots
from coach.progress import LessonProgress, save_progress
from coach.priorities import practical_tasks

LOW, HELP, SOLO = rubric.RATINGS


def library(path: Path) -> None:
    with database(path) as conn:
        conn.executemany("INSERT INTO versions(project,version,metrics) VALUES('secret',?,'{}')",
                         [("A",), ("copy",), ("B",), ("C",)])
        conn.executemany("INSERT INTO version_signals VALUES(?,?)",
                         [(1, "same"), (2, "same"), (3, "other"), (4, "third")])


def test_duplicate_signal_cannot_confirm_even_under_a_different_name(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    library(path)
    for take in (1, 2, 3):
        rubric.save(path, "pulse", take, SOLO, SOLO, "secret observation")
    assert rubric.review_summary(path)["pulse"] == (3, 2, False)
    with pytest.raises(ValueError, match="trùng tín hiệu"):
        rubric.confirm_mastery(path, "pulse", 1, 2, "secret")
    rubric.confirm_mastery(path, "pulse", 1, 3, "valid")
    with pytest.raises(ValueError):
        rubric.confirm_mastery(path, "pulse", 1, 2, "invalid")
    assert rubric.mastery(path, "pulse") == "valid"


def test_old_duplicate_pair_keeps_evidence_but_is_not_counted(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    library(path)
    for take in (1, 2):
        rubric.save(path, "pulse", take, SOLO, SOLO, "secret")
    with database(path) as conn:
        conn.execute("INSERT INTO mastery VALUES('pulse',1,2,'secret')")
    assert not rubric.mastery_evidence(path, "pulse")
    assert rubric.mastery(path, "pulse") is None
    assert len(rubric.reviews(path, "pulse")) == 2
    report = learner_report(path, date.today(), 7)
    assert report.areas[0].confirmed == 0
    assert "secret" not in json.dumps(asdict(report))


def test_only_latest_version_drives_day_and_week(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    library(path)
    day = date.today()
    save_progress(path, "pulse", LessonProgress(True, True, True))
    rubric.save(path, "pulse", 1, SOLO, SOLO, "secret")
    rubric.save(path, "pulse", 3, SOLO, HELP, "secret")
    rubric.save(path, "pulse", 1, LOW, LOW, "old edit")
    row = rubric.practice_evidence(path)["pulse"]
    assert row.previous_execution == LOW and row.focus == "Giải thích"
    planned = daily_practice(path, day, Budget(10, 0, 0, 0))
    task, minutes = planned.lessons[0]
    assert task.skill == "pulse" and minutes == 10 and "Ghi một mốc" in task.action
    week = schedule(path, week_slots(path, day))
    assert week.blocks[0].item.category == "Thực hành"
    assert "secret" not in week.csv().decode("utf-8-sig")
    rubric.save(path, "pulse", 3, SOLO, SOLO, "fixed")
    assert not schedule(path, week_slots(path, day)).blocks
    assert not rubric.mastery(path, "pulse")
    rubric.remove(path, "pulse", 3)
    assert rubric.practice_evidence(path)["pulse"].execution == LOW


def test_prerequisite_and_project_scope(tmp_path: Path) -> None:
    path = tmp_path/"practice.db"
    library(path)
    with database(path) as conn:
        conn.execute("UPDATE versions SET project='new' WHERE id=3")
    rubric.save(path, "piano_triads", 1, LOW, SOLO, "secret")
    rubric.save(path, "piano_triads", 2, HELP, SOLO, "secret")
    rubric.save(path, "piano_triads", 3, SOLO, SOLO, "secret")
    scoped = rubric.practice_evidence(path, "secret")
    assert scoped["piano_triads"].copies == 1
    assert scoped["piano_triads"].previous_execution is None
    assert list(practical_tasks(scoped, set())) == ["pulse"]
    assert not practical_tasks(rubric.practice_evidence(path), set())
    info = asdict(learner_report(path, date.today(), 28))["practical"][0]
    assert info["previous_execution"] == HELP
    assert "secret" not in str(info) and "same" not in str(info)


def test_portfolio_links_to_assessed_skill(tmp_path: Path) -> None:
    path = tmp_path/"practice.sqlite3"
    library(path)
    rubric.save(path, "pulse", 1, LOW, HELP, "secret")
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Portfolio").run()
    next(b for b in app.button if b.label == "Mở bài để luyện lại").click().run()
    assert not app.exception and app.selectbox(key="selected_skill").value == "pulse"


def test_compare_new_take_in_lesson_and_show_its_notes(tmp_path: Path) -> None:
    path = tmp_path/"practice.sqlite3"
    library(path)
    rubric.save(path, "pulse", 1, LOW, HELP, "A evidence")
    with database(path) as conn:
        conn.execute("UPDATE versions SET project='different' WHERE id=3")
        conn.execute("INSERT INTO version_notes(version_id,seconds,note) VALUES(4,0.125,'B attack')")
    rubric.save(path, "pulse", 3, SOLO, SOLO, "other project")
    app = AppTest.from_string(
        f"from pathlib import Path\nfrom coach.curriculum import BY_ID\n"
        f"from coach.assessment_ui import assessment_panel\nassessment_panel(Path({str(path)!r}),BY_ID['pulse'])",
        default_timeout=20).run()
    app.selectbox(key="assessment-project-pulse").set_value("secret").run()
    app.checkbox(key="compare-pulse-4").check().run()
    assert app.selectbox(key="previous-pulse-4").options == ["A"]
    assert any("0.125 s · B attack" in t.value for t in app.text)
    app.checkbox(key="listen-1-4-aligned").check().run()
    assert not app.exception and len(app.get("file_uploader")) == 2
    assert len(rubric.reviews(path, "pulse")) == 2
