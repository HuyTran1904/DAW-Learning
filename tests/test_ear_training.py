from pathlib import Path
from shutil import copyfile

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.ear_training import CHOICES, attempts, difficulty, make_trial, record


@pytest.mark.parametrize("topic", CHOICES)
def test_trial_audio(topic: str) -> None:
    trial = make_trial(topic, 1, 2)
    assert trial == make_trial(topic, 1, 2)
    report = analyze(trial.audio)
    a = report.samples[:32000, 0]
    b = report.samples[-32000:, 0]
    assert np.isclose(np.mean(report.samples[:32000]**2), np.mean(report.samples[-32000:]**2), rtol=.001)
    assert 0 < report.peak < 1
    if topic == "Cao độ":
        peaks = [np.argmax(abs(np.fft.rfft(chunk))) for chunk in (a, b)]
        assert (peaks[1] > peaks[0]) == bool(trial.correct)


def test_retry_and_adaptation(tmp_path: Path) -> None:
    path = tmp_path / "test.db"
    for i in range(3):
        assert record(path, "Cao độ", i, 0, 1, 1)
        assert not record(path, "Cao độ", i, 0, 0, 1)
    assert difficulty(attempts(path, "Cao độ")) == 1
    assert record(path, "Cao độ", 3, 1, 0, 1)
    assert difficulty(attempts(path, "Cao độ")) == 0


def test_play_answer_and_review(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.radio[0].set_value("Luyện tai").run()
    next(r for r in app.radio if r.label == "Bạn nghe thấy gì?").set_value(CHOICES["Cao độ"][1])
    app.button[0].click().run()
    assert not app.exception
    assert "Câu 2" in app.subheader[0].value
    assert len(attempts(tmp_path / "practice.sqlite3", "Cao độ")) == 1


def test_review_dates_follow_latest_trial_and_local_midnight(tmp_path: Path) -> None:
    from datetime import date
    from coach.ear_training import due_reviews
    from coach.history import database

    path = tmp_path / "study.db"
    record(path, "Cao độ", 0, 0, 1, 0)
    record(path, "Cao độ", 1, 1, 1, 1)
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved='2026-12-01 17:01:00'")
    assert not due_reviews(path, date(2026, 12, 5))
    assert due_reviews(path, date(2026, 12, 6)) == [(date(2026, 12, 6), "Cao độ")]
