from pathlib import Path
from unittest.mock import patch

import pytest

from coach.check_install import check_install, main
from coach.curriculum import BY_ID
import launch_exports
import restore_library


def test_install_checks_use_no_learner_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    assert f"{len(BY_ID)} bài" in check_install()
    assert not list(tmp_path.iterdir())
    with patch("coach.lesson_checks.CHECKS", {}):
        assert main() == 1


def test_missing_tcl_keeps_manual_mode_available() -> None:
    tk = pytest.importorskip("tkinter")
    with patch("tkinter.Tcl", side_effect=tk.TclError("unavailable")):
        assert main() == 0
    with patch("tkinter.Tk", side_effect=tk.TclError("unavailable")):
        assert launch_exports.main() == restore_library.main() == 1


def test_windows_launchers_share_the_environment() -> None:
    for name in ("install", "start", "start-exports", "restore"):
        script = Path(__file__).resolve().parents[1]/f"{name}.cmd"
        assert r".venv\Scripts\python.exe" in script.read_text(encoding="utf-8")


def test_console_exports_requires_existing_folder(tmp_path: Path) -> None:
    folder = tmp_path/"Bản xuất"
    folder.mkdir()
    with (patch("builtins.input", side_effect=["", str(tmp_path/"missing"), __file__, f'"{folder}"']),
          patch("launch_exports.subprocess.call", return_value=0) as process):
        assert launch_exports.console_exports() == 0
        assert launch_exports.console_exports() == 1
        assert launch_exports.console_exports() == 1
        process.assert_not_called()
        assert launch_exports.console_exports() == 0
        assert process.call_args.kwargs["env"]["COACH_EXPORT_DIR"] == str(folder.resolve())
        assert process.call_args.args[0][-1] == "127.0.0.1"


def test_console_restore_requires_verified_snapshot_and_consent(tmp_path: Path) -> None:
    from coach.first_session import load_session, save_session

    source = tmp_path/"Bản sao #1.sqlite3"
    target = tmp_path/"practice.sqlite3"
    save_session(source, {"reflection": "new"})
    save_session(target, {"reflection": "old"})
    with patch("builtins.input", side_effect=["", str(tmp_path/"missing"), str(source), "yes",
                                              f'"{source}"', "RESTORE"]):
        assert restore_library.console_restore(target) == 0
        assert restore_library.console_restore(target) == 1
        assert restore_library.console_restore(target) == 0
        assert load_session(target) == {"reflection": "old"}
        assert not list(tmp_path.glob("before-restore-*"))
        assert restore_library.console_restore(target) == 0
        assert load_session(target) == {"reflection": "new"}
        assert load_session(next(tmp_path.glob("before-restore-*"))) == {"reflection": "old"}


@pytest.mark.parametrize("launcher", ["start-exports.cmd", "restore.cmd"])
def test_windows_console_exit_status(launcher: str, tmp_path: Path) -> None:
    import subprocess
    import sys

    root = Path(__file__).resolve().parents[1]
    if sys.platform != "win32" or not (root/".venv/Scripts/python.exe").is_file():
        pytest.skip("Requires Windows launcher environment")
    for answer, code in ((str(tmp_path/"absent"), 1), ("", 0)):
        result = subprocess.run(["cmd.exe", "/d", "/c", launcher, "--console"], cwd=root,
                                input=answer+"\n", capture_output=True, encoding="utf-8", timeout=30)
        assert result.returncode == code, (result.stdout, result.stderr)
        assert "Traceback" not in result.stderr
