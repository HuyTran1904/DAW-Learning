import json

from coach.curriculum import SKILLS
from coach.history import database, latest_project_metrics
from coach.priorities import prioritize
from coach.progress import LessonProgress


def test_fix_replaces_old_evidence_in_same_project(tmp_path):
    path = tmp_path / "practice.sqlite3"
    complete = LessonProgress(True, True, True)
    progress = {s.id: complete for s in SKILLS}
    with database(path) as conn:
        conn.executemany("INSERT INTO versions(project, version, metrics) VALUES (?, ?, ?)", [
            ("Song", "V1", json.dumps({"Rail hits (samples)": 15})),
            ("Song", "V2", json.dumps({"Rail hits (samples)": 0})),
            ("Demo", "take", json.dumps({"Sample peak (dBFS)": None})),
        ])
    task, = prioritize(progress, latest_project_metrics(path))
    assert task.skill == "signal_flow" and "Demo · take" in task.reason


def test_ranking_respects_prerequisites_and_caps_the_list():
    takes = [("Song", "A", {"Rail hits (samples)": 15}), ("Demo", "B", {"Sample peak (dBFS)": None})]
    assert [task.skill for task in prioritize({}, takes)] == ["signal_flow", "pulse"]
    complete = LessonProgress(True, True, True)
    tasks = prioritize({"signal_flow": complete, "gain_staging": complete,
                        "spectrum": LessonProgress(True)}, takes)
    assert [task.skill for task in tasks] == ["signal_flow", "gain_staging", "spectrum"]
    assert tasks[-1].action == next(s.assignment for s in SKILLS if s.id == "spectrum")
    assert prioritize({s.id: complete for s in SKILLS}, []) == []
