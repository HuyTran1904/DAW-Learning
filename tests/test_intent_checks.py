from dataclasses import replace
import sqlite3

from coach.audio import analyze
from coach.grading import grade
from coach.grading_examples import example
from coach.grading_library import index
from coach.first_pilot import evaluate, TEMPLATE


def test_pocket_goal_changes_listening_check_only() -> None:
    task, raw, _, stems = example("pocket")
    task.stems = {name: analyze(data) for name, data in stems.items()}
    mix = analyze(raw)
    with sqlite3.connect(":memory:") as conn:
        index(conn)
        relaxed = grade(conn, mix, replace(task, goal="Giữ độ trễ"))
        tight = grade(conn, mix, replace(task, goal="Bám click"))
        missing = grade(conn, mix, replace(task, aligned=False))
    assert relaxed["measurements"] == tight["measurements"]
    assert relaxed["window_s"] == tight["window_s"]
    assert relaxed["check"] != tight["check"]
    assert "click" in tight["check"] and "độ thả" in relaxed["check"]
    assert "median_ms" not in missing["measurements"] and not missing["window_s"]


def test_pilot_first_sound_and_no_help() -> None:
    data = TEMPLATE.decode("utf-8-sig").strip()+",giay_nghe_dau,buoc_dung\n"
    report = evaluate((data+"a,mau,1,12,0,0,0,0,,,,15,\nb,mau,0,5,1,0,0,0,,,reason,,bat_dau\n").encode())
    assert report.branches[0]["Tự hoàn thành không trợ giúp"] == 1
    assert report.branches[0]["Trung vị giây đến lần nghe đầu"] == 15
    assert report.help_by_stage[0]["Dừng ở bước này"] == 1
    assert b"reason" not in report.download()
