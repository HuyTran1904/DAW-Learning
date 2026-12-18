from io import BytesIO
import sqlite3
from contextlib import closing
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach import history
from coach.audio import analyze
from coach.grading_examples import example
from coach.restore import restore
from coach.settings_ui import erase_library
from coach.version_notes import delete_note, excerpt, project_notes, save_note, signal_id


def test_legacy_snapshots_accept_notes_without_inventing_a_signal_id(tmp_path: Path) -> None:
    path = tmp_path/"old.sqlite3"
    with closing(sqlite3.connect(path)) as old, old:
        old.execute("CREATE TABLE versions(id INTEGER PRIMARY KEY, project TEXT, version TEXT, saved TEXT, metrics TEXT)")
        old.executemany("INSERT INTO versions VALUES(?, 'Cũ', ?, '2026-01-01', ?)",
                        [(1, "A", '{"Duration (s)": 8}'), (2, "B", "{}")])
    with history.database(path) as conn:
        save_note(conn, 1, 7., "Nghe lại cuối câu")
        with pytest.raises(ValueError, match="thời lượng"):
            save_note(conn, 2, 0., "Thiếu mốc")
    with history.database(path) as conn:
        assert project_notes(conn, "Cũ")[0]["seconds"] == 7.
        assert not conn.execute("SELECT * FROM version_signals").fetchall()
        assert conn.execute("SELECT count(*) FROM versions").fetchone() == (2,)


def test_notes_roundtrip_and_version_isolation(tmp_path: Path) -> None:
    path = tmp_path/"test.sqlite3"
    _, a, b, _ = example("design")
    history.save(path, "Nhạc", "A", analyze(a))
    history.save(path, "Nhạc", "B", analyze(b))
    second, first = [r["id"] for r in history.versions(path, "Nhạc")]
    with history.database(path) as conn:
        key = save_note(conn, first, 1.5, " Đuôi nốt ")
        save_note(conn, first, .25, "Đầu nốt")
        for invalid in (-1., 2., float("nan"), float("inf")):
            with pytest.raises(ValueError):
                save_note(conn, first, invalid, "Lỗi")
        for invalid_text in (" ", "a"*4001):
            with pytest.raises(ValueError):
                save_note(conn, first, 0., invalid_text)
        with pytest.raises(ValueError):
            save_note(conn, second, 0., "Sai bản", key)
        delete_note(conn, second, key)
        assert [n["note"] for n in project_notes(conn, "Nhạc")] == ["Đầu nốt", "Đuôi nốt"]
        assert not project_notes(conn, "Khác")
    restored = tmp_path/"restored.sqlite3"
    restore(path, restored)
    with history.database(restored) as conn:
        assert len(project_notes(conn, "Nhạc")) == 2
    history.delete(restored, first)
    with history.database(restored) as conn:
        assert not project_notes(conn, "Nhạc")
        assert conn.execute("SELECT version_id FROM version_signals").fetchall() == [(second,)]
    erase_library(path)
    with history.database(path) as conn:
        assert not conn.execute("SELECT * FROM version_notes").fetchall()
        assert not conn.execute("SELECT * FROM version_signals").fetchall()


def test_excerpt_starts_at_cue_and_rejects_different_audio() -> None:
    _, a, b, _ = example("selection")
    original = analyze(a)
    expected = signal_id(original)
    data, rate = sf.read(BytesIO(excerpt(original, expected, 1.25)))
    assert rate == original.rate
    np.testing.assert_array_equal(data, original.samples[round(1.25*rate):])
    with pytest.raises(ValueError, match="khác"):
        excerpt(analyze(b), expected, 1.25)


def test_notes_ui_with_one_version(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    path = tmp_path/"practice.sqlite3"
    _, a, _, _ = example("design")
    history.save(path, "Nhạc", "A", analyze(a))
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    app.radio(key="page").set_value("Lịch sử dự án").run()
    app.number_input[0].set_value(.25)
    app.text_area[0].set_value("Nghe phần đuôi")
    next(b for b in app.button if b.label=="Lưu ghi chú").click().run()
    assert not app.exception and app.success
    assert app.text_area[0].value == "Nghe phần đuôi"
    with patch("streamlit.file_uploader", return_value=BytesIO(a)):
        app.run()
        assert app.get("audio")
    app.text_area[0].set_value("Thử giảm Decay")
    next(b for b in app.button if b.label=="Cập nhật ghi chú").click().run()
    assert not app.exception
    app.radio(key="page").set_value("Portfolio").run()
    assert any("Thử giảm Decay" in t.value for t in app.text)
    app.radio(key="page").set_value("Lịch sử dự án").run()
    app.selectbox(key="cue_1").set_value(1).run()
    next(c for c in app.checkbox if c.label=="Xác nhận xóa ghi chú này").check().run()
    next(b for b in app.button if b.label=="Xóa ghi chú").click().run()
    assert not app.exception
    with history.database(path) as conn:
        assert not project_notes(conn, "Nhạc")
