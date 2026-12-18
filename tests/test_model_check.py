from pathlib import Path
from shutil import copyfile
from unittest.mock import MagicMock, patch

import pytest
from streamlit.testing.v1 import AppTest

from coach.model_check import probe_model
from coach.tutor import LocalOllama


def test_discovery_local_only_and_invalid_responses() -> None:
    local = LocalOllama()
    with patch("coach.tutor.HTTPConnection") as connection:
        reply = connection.return_value.getresponse.return_value
        reply.status = 200
        reply.read.return_value = (b'{"models":[{"name":"example:cloud"},{"name":"ok"},'
                                   b'{"name":"ok"},{"name":"other","remote_host":"example"}]}')
        assert local.installed() == ["ok"]
        connection.assert_called_once_with("127.0.0.1", 11434, timeout=10)
        connection.return_value.request.assert_called_once_with("GET", "/api/tags")
        connection.return_value.close.assert_called_once()
    for value in ({}, {"models": [None]}, OSError("offline")):
        with patch.object(local, "_request", side_effect=[value]), pytest.raises(ValueError):
            local.installed()


def test_probe_uses_only_generated_measurements() -> None:
    provider = MagicMock()
    provider.choose.side_effect = lambda model, evidence, lesson: lesson.questions[0]
    provider.route.return_value = "Loudness"
    assert -20 < probe_model("example", provider) < -10
    facts = provider.route.call_args.args[2]
    assert facts["sample_peak_fs"] == pytest.approx(.2, abs=.001)
    assert set(facts) == {"format", "sample_peak_fs", "rms_fs", "full_scale_samples", "integrated_lufs"}
    provider.route.return_value = None
    with pytest.raises(ValueError):
        probe_model("example", provider)


def test_settings_discovery_opt_in(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    with patch.object(LocalOllama, "installed", return_value=[]) as discover, \
            patch.object(LocalOllama, "_post", side_effect=AssertionError("Unexpected inference")):
        app = AppTest.from_file(str(entry), default_timeout=20).run()
        app.sidebar.radio[0].set_value("Dữ liệu và quyền riêng tư").run()
        discover.assert_not_called()
        next(b for b in app.button if b.label.startswith("Kiểm tra kết nối")).click().run()
        assert any("Chưa tìm thấy mô hình" in i.value for i in app.info)
        assert not app.exception
