from pathlib import Path
from shutil import copyfile

from streamlit.testing.v1 import AppTest

from coach.diagnostic import DOMAINS, practice_start
from coach.lesson_checks import CHECKS, responses
from coach.progress import LessonProgress


def test_recommendation_walks_to_unfinished_prerequisite() -> None:
    assert len(DOMAINS) == 8 and DOMAINS.keys() <= CHECKS.keys()
    done = LessonProgress(True, True, True)
    assert practice_start("eq", {}) == "signal_flow"
    assert practice_start("eq", {"signal_flow": done}) == "gain_staging"
    assert practice_start("keys", {"pulse": done}) == "keys"


def test_diagnostic_saves_and_resumes(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    def open_test() -> AppTest:
        app = AppTest.from_file(str(entry), default_timeout=20).run()
        return app.sidebar.radio[0].set_value("Khảo sát kiến thức").run()
    app = open_test()
    check = CHECKS["keys"]
    next(r for r in app.radio if r.label == check.question).set_value(check.alternative)
    next(b for b in app.button if b.label == "Lưu câu trả lời").click().run()
    assert not app.exception and app.selectbox[0].value == "keys"
    assert app.button(key="diagnostic-open-keys")
    next(b for b in app.button if b.label == "Câu chưa làm tiếp theo").click().run()
    assert app.selectbox[0].value == "piano_triads"
    app = open_test()
    assert app.selectbox[0].value == "piano_triads"
    assert responses(tmp_path / "practice.sqlite3") == {"keys": check.alternative}
    app.button(key="diagnostic-open-keys").click().run()
    assert app.selectbox(key="selected_skill").value == "pulse"
