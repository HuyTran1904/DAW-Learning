from datetime import date
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.first_session import save_session
from coach.lesson_checks import CHECKS, save_response
from coach.mentor import practice_for
from coach.planner import Budget, save_plan
from coach.progress import LessonProgress, save_progress
from test_audio import wav


def test_location_handles_silence_stereo_ties_and_chunk_boundary() -> None:
    signal = np.zeros((66000, 2))
    assert analyze(wav(signal)).peak_location is None
    signal[65536, 1] = -.75
    signal[65537, 0] = .75
    assert analyze(wav(signal)).peak_location == (65536, 1)


def test_practice_uses_goal_budget_and_evidence(tmp_path: Path) -> None:
    path = tmp_path / "study.db"
    day = date(2026, 12, 17)
    save_session(path, {"short": "Thu demo", "minutes": "5"})
    practice = practice_for(path, day, "gain_staging")
    assert (practice.skill, practice.minutes, practice.goal) == ("signal_flow", 5, "Thu demo")
    assert "A/B" in practice.reason
    save_progress(path, "signal_flow", LessonProgress(True, True, True))
    save_plan(path, day, Budget(60, 0, 0, 0), "Thu mới")
    check = CHECKS["gain_staging"]
    save_response(path, check.skill, check.alternative)
    updated = practice_for(path, day, check.skill)
    assert (updated.skill, updated.goal) == ("gain_staging", "Thu mới")
    assert "cần ôn" in updated.reason
    save_plan(path, day, Budget(10, 10, 0, 0), "")
    assert practice_for(path, day, check.skill).minutes == 0


def test_offline_question_and_analyzer_to_lesson(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    save_session(tmp_path / "practice.sqlite3", {"short": "đuôi bass", "minutes": "8"})
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    with patch("coach.tutor.LocalOllama._post", side_effect=AssertionError("Unexpected inference")):
        app.sidebar.radio[0].set_value("Gia sư sản xuất nhạc").run()
        assert not app.exception and app.get("link_button")
        assert app.text_input[0].value == "đuôi bass"
        app.text_input[0].set_value("xxyyzz").run()
        assert not app.get("link_button") and app.info
        with patch("streamlit.file_uploader", return_value=BytesIO(wav(np.zeros(16000)))):
            app.sidebar.radio[0].set_value("Audio Analyzer").run()
            app.button(key="mentor-open-lesson").click().run()
        assert not app.exception and app.selectbox(key="selected_skill").value == "signal_flow"


def test_project_mentor_reopens_measured_pair_and_ordered_note(tmp_path: Path) -> None:
    from coach.history import save, save_review, versions
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    path = tmp_path / "practice.sqlite3"
    signal = np.zeros((48000, 2))
    signal[12000, 1] = .5
    save(path, "Demo", "A", analyze(wav(signal)))
    save(path, "Demo", "B", analyze(wav(.5 * signal)))
    b, a = versions(path, "Demo")
    save_review(path, a["id"], b["id"], "Nghe lại cú gõ thứ nhất")
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Gia sư sản xuất nhạc").run()
    next(r for r in app.radio if r.label == "Nội dung buổi học").set_value("Xem lại bản xuất").run()
    assert not app.exception
    assert any("-6.02 dB" in t.value for t in app.markdown)
    assert any("0.250 s trên kênh 2" in t.value for t in app.markdown)
    assert any("cú gõ thứ nhất" in t.value for t in app.text)
    next(s for s in app.selectbox if s.label == "Bản muốn kiểm tra (B)").set_value("A").run()
    assert any("+6.02 dB" in t.value for t in app.markdown)
    assert not any("cú gõ thứ nhất" in t.value for t in app.text)


def test_partial_snapshots_withhold_gain_exercise_result() -> None:
    from coach.mentor import saved_skill
    from coach.reassessment import reassess
    assert saved_skill({}) is None
    assert saved_skill({"Rail hits (samples)": 0}) is None
    old = {"Sample peak (dBFS)": -10., "Rail hits (samples)": 0, "RMS (dBFS)": -20.}
    assert "cùng cấu hình" in reassess(old, old)[1]
    assert "độ lệch" not in reassess(old, old)[1]
