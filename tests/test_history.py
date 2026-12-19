import json
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach import history
from coach.audio import analyze
from coach.curriculum import SKILLS
from coach.reassessment import reassess


def take(gain: float) -> bytes:
    buffer = BytesIO()
    seconds = np.arange(48000) / 48000
    sf.write(buffer, gain * np.sin(2*np.pi*440*seconds), 48000, format="WAV", subtype="FLOAT")
    return buffer.getvalue()


def test_named_versions(tmp_path):
    path = tmp_path / "practice.sqlite3"
    quiet = analyze(take(0.15))
    loud = analyze(take(0.3))
    history.save(path, " Song ", "V1", quiet)
    history.save(path, "Song", "V2", loud)
    history.save(path, "Another", "V1", loud)
    with pytest.raises(ValueError):
        history.save(path, "Song", " V1 ", loud)
    with pytest.raises(ValueError):
        history.save(path, " ", "V3", quiet)
    second, first = history.versions(path, "Song")
    changes = history.compare(json.loads(first["metrics"]), json.loads(second["metrics"]))
    deltas = {row["Chỉ số"]: row["B − A"] for row in changes}
    assert deltas["RMS (dBFS)"] == pytest.approx(6.0206)
    assert deltas["Integrated loudness (LUFS)"] == pytest.approx(6.0206)
    assert history.compare({"level": None}, {"level": 0})[0]["B − A"] is None
    history.save_review(path, first["id"], second["id"], "Keep V1")
    assert history.review_note(path, second["id"], first["id"]) == ""
    with pytest.raises(ValueError):
        history.save_review(path, first["id"], history.versions(path, "Another")[0]["id"], "different project")
    history.delete(path, second["id"])
    assert history.review_note(path, first["id"], second["id"]) == ""
    assert len(history.versions(path, "Song")) == 1
    assert len(history.versions(path, "Another")) == 1


def test_save_compare_delete_through_ui(tmp_path):
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=30)
    app.run().button(key="studio-page-Audio Analyzer").click().run()
    for version, gain in [("V1", 0.1), ("V2", 0.2)]:
        with patch("streamlit.file_uploader", return_value=BytesIO(take(gain))):
            app.run()
            app.text_input[0].set_value("Demo")
            app.text_input[1].set_value(version)
            app.button[0].click().run()
            assert app.success and not app.exception
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    app.sidebar.radio[0].set_value("Lịch sử dự án").run()
    assert [box.value for box in app.selectbox] == ["Demo", "V2", "V1"]
    assert "B − A" in app.dataframe[0].value.columns
    assert any("+6.02 dB" in item.value for item in app.markdown)
    app.text_area[0].set_value("Compared at matched playback level.")
    app.button[0].click().run()
    assert app.success and not app.exception
    app.sidebar.radio[0].set_value("Cây kỹ năng").run()
    app.selectbox[0].set_value("gain_staging").run()
    app.text_area[0].set_value("Recording course, lesson 2")
    app.text_area[1].set_value("Demo V1 and V2: RMS increased by 6.02 dB.")
    for item in app.checkbox:
        item.check()
    app.button(key="FormSubmitter:practice_gain_staging-Lưu tiến độ").click().run()
    assert app.success
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    app.sidebar.radio[0].set_value("Cây kỹ năng").run()
    assert not any(item.value for item in app.checkbox)
    assert app.text_area[0].value == ""
    app.selectbox[0].set_value("gain_staging").run()
    assert all(item.value for item in app.checkbox)
    assert "lesson 2" in app.text_area[0].value and "6.02" in app.text_area[1].value
    assert any(f"1/{len(SKILLS)}" in item.value for item in app.caption)
    app.radio(key="page").set_value("Lịch sử dự án").run()
    assert app.text_area[0].value == "Compared at matched playback level."
    assert app.button(key="delete_version").disabled
    app.checkbox[0].check().run()
    app.button(key="delete_version").click().run()
    assert app.selectbox[1].value == "V1"
    assert len(app.selectbox) == 2
    assert not app.exception


def test_reassessment_silence_and_full_scale():
    silent = history.snapshot(analyze(take(0)))
    clipped = history.snapshot(analyze(take(1.2)))
    fixed = history.snapshot(analyze(take(.5)))
    assert "đã có tín hiệu" in reassess(silent, fixed)[1]
    assert "im lặng" in reassess(clipped, silent)[1]
    assert "B = 0" in reassess(clipped, fixed)[1]
    assert "cùng cấu hình" in reassess(clipped, {**fixed, "Channels": 2})[1]
    assert reassess({}, fixed)[0] == "Thiếu số đo"
