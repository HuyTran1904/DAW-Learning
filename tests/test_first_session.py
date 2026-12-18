from pathlib import Path
from shutil import copyfile

from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.first_session import load_session, starter_audio
from coach.settings_ui import erase_library


def test_starter_reopens_without_audio(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    def open_page() -> AppTest:
        app = AppTest.from_file(str(entry), default_timeout=20).run()
        return app.radio[0].set_value("Buổi học đầu tiên").run()

    app = open_page()
    app.number_input[0].set_value(15)
    app.button[0].click().run()
    app.checkbox[0].check()
    app.text_area[0].set_value("Bản B ở phách 1")
    next(b for b in app.button if b.label == "Lưu buổi học").click().run()
    app = open_page()
    assert not app.exception
    assert app.checkbox[0].value and app.number_input[0].value == 15
    assert app.text_area[0].value == "Bản B ở phách 1"
    path = tmp_path / "practice.sqlite3"
    erase_library(path)
    assert not load_session(path)


def test_sample_gain_pair() -> None:
    a, b = (analyze(starter_audio(revised)) for revised in (False, True))
    assert a.samples.shape == b.samples.shape == (88200, 1)
    assert 0 < b.peak < a.peak < 1
    assert starter_audio(False) == starter_audio(False)

def test_short_generated_audio_survives_page_change() -> None:
    import base64
    from coach.ab_player import lesson_audio_uri
    from coach.ear_training import make_trial

    for clip in (starter_audio(False), starter_audio(True), make_trial("Nhận biết sidechain", 0, 0).audio):
        uri = lesson_audio_uri(clip)
        assert isinstance(uri, str) and uri.startswith("data:audio/wav;base64,")
        assert base64.b64decode(uri.split(",", 1)[1], validate=True) == clip
    large = bytes(512 * 1024 + 1)
    assert lesson_audio_uri(large) is large
