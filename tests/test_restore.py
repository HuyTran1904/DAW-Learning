from pathlib import Path
import sqlite3
from unittest.mock import patch

import pytest

from coach.first_session import load_session, save_session
from coach.imitation import TAPS, exercise, assess, save_result, evidence
from coach.history import database
from coach.restore import restore, RestoreCancelled
from coach.settings_ui import checked_backup
from coach.version_notes import save_note, project_notes
import restore_library


def test_restore_and_undo_with_practice_history(tmp_path: Path) -> None:
    source = tmp_path/"Bản sao #1.sqlite3"
    target = tmp_path/"practice.sqlite3"
    task = exercise(TAPS, 0, 0)
    save_result(source, task, assess(task, task.wav()))
    save_session(target, {"reflection": "old"})
    undo = restore(source, target)
    assert undo and evidence(target, TAPS) == evidence(source, TAPS)
    assert not load_session(target)
    restore(undo, target)
    assert load_session(target) == {"reflection": "old"}
    assert not evidence(target, TAPS)
    assert restore(source, tmp_path/"fresh.sqlite3") is None


def test_bad_backups_do_not_replace_current_library(tmp_path: Path) -> None:
    target = tmp_path/"practice.sqlite3"
    save_session(target, {"reflection": "keep"})
    bad = tmp_path/"invalid.sqlite3"
    bad.write_bytes(b"broken database")
    empty = tmp_path/"unrelated.sqlite3"
    empty.touch()
    for source in (target, bad, empty, tmp_path/"missing.sqlite3"):
        with pytest.raises((ValueError, sqlite3.Error, OSError)):
            restore(source, target)
        assert load_session(target) == {"reflection": "keep"}
    assert not list(tmp_path.glob("before-restore-*"))


def test_checked_backup_preview_cancel_and_restore(tmp_path: Path) -> None:
    original = tmp_path/"original.db"
    target = tmp_path/"current.db"
    source = tmp_path/"bản sao.sqlite3"
    with database(original) as conn:
        conn.execute("INSERT INTO versions(project,version,metrics) VALUES('Song','V1',?)",
                     ('{"Duration (s)": 2, "RMS (dBFS)": null}',))
        save_note(conn, 1, 1.25, "Thử lại")
    data, counts = checked_backup(original)
    assert counts["Phiên bản"] == counts["Ghi chú theo thời gian"] == 1
    assert counts["Lượt luyện tai"] == 0
    source.write_bytes(data)
    save_session(target, {"reflection":"keep"})
    before = target.read_bytes()
    with pytest.raises(RestoreCancelled):
        restore(source, target, confirm=lambda _: False)
    assert target.read_bytes() == before
    assert not list(tmp_path.glob("before-restore-*"))
    previous = restore(source, target, confirm=lambda shown: shown == counts)
    assert previous and load_session(previous) == {"reflection":"keep"}
    assert source.read_bytes() == data
    with database(target) as conn:
        assert project_notes(conn, "Song")[0]["seconds"] == 1.25


@pytest.mark.parametrize("bad_sql", [
    "UPDATE versions SET metrics='bad'",
    "UPDATE versions SET metrics='[]'",
    """UPDATE versions SET metrics='{"Duration (s)": "2"}'""",
    """UPDATE versions SET metrics='{"Duration (s)": NaN}'""",
    "UPDATE version_notes SET seconds=2",
    """INSERT INTO grade_cases VALUES('Song','A','{}')""",
    """INSERT INTO grading_reviews VALUES('[]')""",
])
def test_corrupt_records_rejected_before_preview(tmp_path: Path, bad_sql: str) -> None:
    source, target = tmp_path/"source.db", tmp_path/"current.db"
    save_session(target, {"reflection":"keep"})
    before = target.read_bytes()
    with database(source) as conn:
        conn.execute("INSERT INTO versions(project,version,metrics) VALUES('Song','V1',?)",
                     ('{"Duration (s)": 2}',))
        save_note(conn, 1, 1., "Ghi chú")
        conn.execute("CREATE TABLE grade_cases(project,take,payload)")
        conn.execute("CREATE TABLE grading_reviews(payload)")
        conn.execute(bad_sql)
    with pytest.raises(ValueError):
        checked_backup(source)
    with pytest.raises(ValueError):
        restore(source, target, confirm=lambda _: pytest.fail("Unexpected preview"))
    assert target.read_bytes() == before
    assert not list(tmp_path.glob("before-restore-*"))


def test_recover_when_old_library_contains_broken_json(tmp_path: Path) -> None:
    source, target = tmp_path/"good.db", tmp_path/"broken.db"
    save_session(source, {"reflection":"restored"})
    with database(target) as conn:
        conn.execute("INSERT INTO versions(project,version,metrics) VALUES('Song','V1','bad')")
    previous = restore(source, target)
    assert previous and load_session(target) == {"reflection":"restored"}
    with database(previous) as conn:
        assert conn.execute("SELECT metrics FROM versions").fetchone() == ("bad",)


def test_windows_preview_defaults_to_cancel(tmp_path: Path) -> None:
    pytest.importorskip("tkinter")
    source = tmp_path/"Bản sao.db"
    save_session(source, {"reflection":"private"})
    with (patch.object(restore_library, "__file__", str(tmp_path/"restore_library.py")),
          patch("tkinter.Tk") as root,
          patch("tkinter.filedialog.askopenfilename", return_value=str(source)),
          patch("tkinter.messagebox.askyesno", return_value=False) as confirm,
          patch("tkinter.messagebox.showinfo") as success):
        assert restore_library.main() == 0
        assert confirm.call_args.kwargs["default"] == "no"
        assert "Phiên bản · 0" in confirm.call_args.args[1]
        assert "Mục lưu buổi đầu · 1" in confirm.call_args.args[1]
        assert "private" not in confirm.call_args.args[1]
        root.return_value.destroy.assert_called_once()
        success.assert_not_called()
    assert not (tmp_path/"practice.sqlite3").exists()
