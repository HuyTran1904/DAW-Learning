from datetime import date
from pathlib import Path
from shutil import copyfile

from streamlit.testing.v1 import AppTest

from coach.curriculum import BY_ID
from coach.daily_practice import daily_practice
from coach.first_session import load_session, save_session
from coach.learning_path import learning_path
from coach.planner import Budget
from coach.priorities import prioritize
from coach.progress import LessonProgress, save_progress


def test_paths_include_each_dependency_once_before_the_lesson() -> None:
    assert not learning_path("obsolete")
    for target in BY_ID:
        route = learning_path(target)
        assert route[-1] == target and len(route) == len(set(route))
        for i, key in enumerate(route):
            assert set(BY_ID[key].prerequisites) <= set(route[:i])
    assert learning_path("piano_triads") == ("pulse", "piano_triads")


def test_focus_respects_deadlines_evidence_and_review() -> None:
    day = date(2026, 12, 17)
    assert prioritize({}, [], target="obsolete") == prioritize({}, [])
    assert prioritize({}, [], target="piano_triads")[0].skill == "pulse"
    assert prioritize({}, [], {"eq":day.isoformat()}, study_day=day, target="piano_triads")[0].skill == "signal_flow"
    takes = [("Demo", "A", {"Sample peak (dBFS)":None})]
    assert prioritize({}, takes, target="piano_triads")[0].skill == "signal_flow"
    assert prioritize({}, [], quiz_review={"signal_flow"}, target="piano_triads")[0].skill == "signal_flow"


def test_daily_path_moves_forward_and_respects_minutes(tmp_path: Path) -> None:
    path = tmp_path/"practice.sqlite3"
    day = date(2026, 12, 17)
    save_session(path, {"target":"piano_triads"})
    budget = Budget(15, 5, 0, 0)
    plan = daily_practice(path, day, budget)
    assert [(task.skill, minutes) for task, minutes in plan.lessons] == [("pulse", 10)]
    save_progress(path, "pulse", LessonProgress(True, True, True))
    assert daily_practice(path, day, budget).lessons[0][0].skill == "piano_triads"
    save_progress(path, "piano_triads", LessonProgress(True, True, True))
    assert daily_practice(path, day, budget).lessons[0][0].skill == "signal_flow"
    assert not daily_practice(path, day, Budget(0, 0, 0, 0)).lessons


def test_choose_reopen_navigate_and_remove_goal(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    db = tmp_path/"practice.sqlite3"
    save_session(db, {"minutes":"10"})
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    app.radio(key="page").set_value("Buổi học đầu tiên").run()
    app.selectbox(key="starter_target").set_value("piano_triads")
    app.button[0].click().run()
    assert not app.exception and load_session(db)["target"] == "piano_triads"
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    app.radio(key="page").set_value("Tổng quan").run()
    assert app.button(key="planned-pulse")
    app.button(key="route-next").click().run()
    assert app.selectbox(key="selected_skill").value == "pulse"
    app.radio(key="page").set_value("Lịch học ngày").run()
    assert app.button(key="planned-pulse")
    app.radio(key="page").set_value("Buổi học đầu tiên").run()
    app.selectbox(key="starter_target").set_value("")
    app.button[0].click().run()
    assert not app.exception and not load_session(db)["target"]
    app.radio(key="page").set_value("Tổng quan").run()
    assert app.button(key="planned-signal_flow")


def test_suggested_goal_uses_week_then_long_term_then_levels() -> None:
    from coach.first_session import LEVELS, initial_goal, profile_minutes

    profile = {"short": "hoc hop am ba", "long": "de esser", "piano": LEVELS[0]}
    assert initial_goal(profile)[0] == "piano_triads"
    assert initial_goal(dict(profile, short=""))[0] == "de_essing"
    assert initial_goal({"daw": LEVELS[0]})[0] == "signal_flow"
    assert initial_goal({"voice": LEVELS[0]})[0] == "mic_placement"
    assert [profile_minutes(s) for s in ("", "-1", "241", "1", "240", "0"*5000)] == [20, 20, 20, 1, 240, 20]


def test_preview_does_not_change_schedule_until_accepted(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    db = tmp_path/"practice.sqlite3"
    save_session(db, {"minutes":"invalid", "daw":"old", "short":"hợp âm ba"})
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    app.radio(key="page").set_value("Buổi học đầu tiên").run()
    assert not app.exception and "target" not in load_session(db)
    assert app.number_input[0].value == 20
    app.button(key="suggested-goal").click().run()
    assert not app.exception and app.selectbox(key="starter_target").value == "piano_triads"
    assert load_session(db)["target"] == "piano_triads"
    assert daily_practice(db, date(2026, 12, 18), Budget(10, 0, 0, 0)).lessons[0][0].skill == "pulse"
