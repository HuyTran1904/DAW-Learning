from io import BytesIO
import json
from pathlib import Path
from shutil import copyfile

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.audio import Report, analyze
from coach.curriculum import SKILLS
from coach.history import latest_project_metrics, practice_patterns, save, versions
from coach.mentor import saved_skill
from coach.priorities import prioritize
from coach.progress import LessonProgress
from coach.settings_ui import checked_backup
from coach.version_analysis import (CANCELLED, CREST, FOLD_TIME, HOT_TIME, PEAK, SAMPLE,
                                    listening_points, version_metrics)


def recording(samples: np.ndarray) -> Report:
    buf = BytesIO()
    sf.write(buf, samples, 16000, format="WAV", subtype="FLOAT")
    return analyze(buf.getvalue())


def test_timed_fold_and_planner_follow_latest(tmp_path: Path) -> None:
    path = tmp_path / "library.db"
    tone = .25 * np.sin(2 * np.pi * 220 * np.arange(32000) / 16000)
    audio = np.column_stack((tone, tone))
    audio[16000:24000, 1] *= -1
    save(path, "Demo", "A", recording(audio))
    _, _, metrics = latest_project_metrics(path)[0]
    assert metrics[CANCELLED] == 1 and metrics[FOLD_TIME] == 1
    assert metrics[CREST] == pytest.approx(3.01, abs=.01)
    assert saved_skill(metrics) == "stereo_width"
    points = listening_points(metrics)
    assert points[0].start == 1 and points[0].end == 1.5
    assert all(p.limitation and p.check and p.evidence for p in points)
    progress = {s.id: LessonProgress(True, True, True) for s in SKILLS}
    assert prioritize(progress, latest_project_metrics(path))[0].skill == "stereo_width"
    save(path, "Demo", "B", recording(np.column_stack((tone, tone))))
    assert not prioritize(progress, latest_project_metrics(path))
    assert practice_patterns(path)[0]["Dự án còn gặp ở bản mới nhất"] == 0
    assert checked_backup(path)[1]["Phiên bản"] == 2


def test_peak_and_partial_final_window(tmp_path: Path) -> None:
    phase = np.arange(16000) * np.pi / 2
    audio = .8 * (np.cos(phase) + np.sin(phase))
    path = tmp_path / "library.db"
    save(path, "Synth", "A", recording(audio))
    metrics = json.loads(versions(path, "Synth")[0]["metrics"])
    assert metrics[SAMPLE] < 0 < metrics[PEAK]
    assert saved_skill(metrics) == "intersample_peak"
    assert saved_skill({**metrics, "Rail hits (samples)": 1}) == "gain_staging"
    audio = np.r_[np.zeros(10933), np.full(6400, .3)]
    assert version_metrics(recording(audio))[HOT_TIME] == 10933/16000
    assert not listening_points({"Duration (s)": 1, SAMPLE: -3})
    assert HOT_TIME not in version_metrics(recording(np.zeros(1200)))


def test_trend_and_mentor_in_app(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    for index in range(3):
        save(tmp_path / "practice.sqlite3", "Demo", str(index),
             recording(np.sin(np.arange(16000) / 7) * (.1 + index * .1)))
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Lịch sử dự án").run()
    app.radio(key="trend-metric").set_value(CREST).run()
    assert app.dataframe[1].value["Phiên bản"].tolist() == ["0", "1", "2"]
    app.sidebar.radio[0].set_value("Gia sư sản xuất nhạc").run()
    next(r for r in app.radio if r.label == "Nội dung buổi học").set_value("Xem lại bản xuất").run()
    app.button(key="point-3-crest_factor").click().run()
    assert app.selectbox(key="selected_skill").value == "crest_factor"
    assert not app.exception
