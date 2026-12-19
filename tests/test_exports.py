import os
from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from coach.audio import MAX_UPLOAD_BYTES
from coach.exports import recent_exports, read_export
from launch_exports import main


def test_discovery_only_direct_supported_files(tmp_path: Path) -> None:
    for name in ("~mix.wav", ".tmp.wav", "skip.mp3", "mix.flp", "Bản thu.WAV", "b.flac"):
        (tmp_path / name).write_bytes(b"sample")
    folder = tmp_path / "session.wav"
    folder.mkdir()
    (folder / "nested.wav").write_bytes(b"sample")
    assert {x.path.name for x in recent_exports(tmp_path, ["wav", "flac"])} == {"Bản thu.WAV", "b.flac"}


def test_latest_ten_by_mtime(tmp_path: Path) -> None:
    for i in range(12):
        path = tmp_path / f"{i}.wav"
        path.touch()
        os.utime(path, (1700000000+i, 1700000000+i))
    assert [x.path.stem for x in recent_exports(tmp_path, ["wav"])] == [str(i) for i in range(11, 1, -1)]


def test_export_replaced_during_read(tmp_path: Path) -> None:
    path = tmp_path / "mix.wav"
    path.write_bytes(b"first")
    item, = recent_exports(tmp_path, ["wav"])
    assert read_export(item) == b"first"
    with patch("coach.exports.inspect_export", side_effect=[item, None]):
        with pytest.raises(ValueError, match="thay đổi"):
            read_export(item)
    path.write_bytes(b"second")
    with pytest.raises(ValueError, match="thay đổi"):
        read_export(item)
    path.rename(tmp_path / "done.wav")
    with pytest.raises(FileNotFoundError):
        read_export(item)


@pytest.mark.parametrize("size", [0, MAX_UPLOAD_BYTES+1])
def test_invalid_size_rejected_before_read(tmp_path: Path, size: int) -> None:
    with (tmp_path / "mix.wav").open("wb") as output:
        output.truncate(size)
    item, = recent_exports(tmp_path, ["wav"])
    with patch.object(Path, "open", side_effect=AssertionError), pytest.raises(ValueError, match="96 MiB"):
        read_export(item)


def test_export_ui_waits_for_stability_and_keeps_snapshot(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    folder = tmp_path / "render"
    monkeypatch.setenv("COACH_EXPORT_DIR", str(folder))
    app = AppTest.from_string("from coach.analyzer_ui import analyzer_input\nanalyzer_input(['wav'])")
    with patch("coach.analyzer_ui.monotonic") as clock:
        clock.return_value = 0
        app.run()
        assert app.warning and not app.exception
        folder.mkdir()
        app.run()
        assert app.info
        path = folder / "test.wav"
        path.write_bytes(b"start")
        app.run()
        assert not app.button
        clock.return_value = 4
        path.write_bytes(b"complete")
        app.run()
        assert not app.button
        clock.return_value = 8
        app.run()
        app.button[0].click().run()
        path.write_bytes(b"new")
        app.run()
        assert app.session_state.export_take[2] == b"complete"
        app.button[0].click().run()
        assert "export_take" not in app.session_state and not app.exception


def test_launcher_uses_only_selected_directory(tmp_path: Path) -> None:
    pytest.importorskip("tkinter")
    with patch("tkinter.Tk"), patch("tkinter.filedialog.askdirectory", side_effect=["", str(tmp_path)]), \
            patch("launch_exports.subprocess.call", return_value=0) as run:
        assert main() == 0
        run.assert_not_called()
        assert main() == 0
        assert run.call_args.kwargs["env"]["COACH_EXPORT_DIR"] == str(tmp_path)
        assert run.call_args.args[0][-1] == "127.0.0.1"
