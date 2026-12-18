from pathlib import Path
from shutil import copyfile

import pytest
from streamlit.testing.v1 import AppTest

from coach import assessments, history


def test_repeated_reviews_edit_and_cascade(tmp_path):
    path = tmp_path / "practice.sqlite3"
    with history.database(path) as conn:
        conn.executemany("INSERT INTO versions(project,version,metrics) VALUES('Song',?, '{}')", [("A",), ("B",)])
    levels = assessments.RATINGS
    for take in (1, 2):
        assessments.save(path, "pulse", take, levels[0], levels[1], "Bar four ahead of click")
    assessments.save(path, "pulse", 2, levels[2], levels[2], "Repeated on a new phrase")
    rows = assessments.reviews(path, "pulse")
    assert [r["take"] for r in rows] == [2, 1]
    assert rows[0]["execution"] == levels[2]
    with pytest.raises(ValueError):
        assessments.save(path, "pulse", 2, levels[2], levels[2], "  ")
    history.delete(path, 1)
    assert len(assessments.reviews(path, "pulse")) == 1
    assessments.remove(path, "pulse", 2)
    assert not assessments.reviews(path, "pulse")
    assert len(history.versions(path, "Song")) == 1


def test_rubric_reopens_in_curriculum(tmp_path):
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    with history.database(tmp_path / "practice.sqlite3") as conn:
        conn.execute("INSERT INTO versions(project,version,metrics) VALUES('Song','A','{}')")
    def open_lesson():
        app = AppTest.from_file(str(entry), default_timeout=20).run()
        app.radio(key="page").set_value("Cây kỹ năng").run()
        app.selectbox(key="selected_skill").set_value("piano_triads").run()
        return app
    app = open_lesson()
    for radio in app.radio:
        if radio.key != "page":
            radio.set_value(assessments.RATINGS[1])
    app.text_area[-1].set_value("Second chord transition arrived late.")
    next(b for b in app.button if b.label == "Lưu đánh giá").click().run()
    reopened = open_lesson()
    assert reopened.text_area[-1].value == "Second chord transition arrived late."
    assert len(reopened.dataframe[0].value) == 1 and not reopened.exception


def test_confirmed_evidence_survives_edits_and_reopens(tmp_path):
    path = tmp_path / "practice.sqlite3"
    with history.database(path) as conn:
        conn.executemany("INSERT INTO versions(project,version,metrics) VALUES('Song',?, '{}')",
                         [("First",), ("Second",), ("Third",)])
    highest = assessments.RATINGS[-1]
    for take in (1, 2, 3):
        assessments.save(path, "pulse", take, highest, highest, f"Practice {take}")
    assessments.confirm_mastery(path, "pulse", 2, 1, "Repeated at two tempos")

    assessments.save(path, "pulse", 1, highest, highest, "Practice 1")
    assessments.save(path, "pulse", 2, highest, highest, "Counted bars 5 and 6")
    assessments.save(path, "pulse", 3, highest, assessments.RATINGS[0], "Try again")

    assert assessments.mastery(path, "pulse") == "Repeated at two tempos"
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.radio(key="page").set_value("Cây kỹ năng").run()
    app.selectbox(key="selected_skill").set_value("pulse").run()
    assert not app.exception
    cited = app.table[0].value
    assert list(cited["Phiên bản"]) == ["Second", "First"]
    assert list(cited["Minh chứng"]) == ["Counted bars 5 and 6", "Practice 1"]

    history.delete(path, 2)
    assert assessments.mastery(path, "pulse") is None
    assert assessments.mastery_evidence(path, "pulse") == []
