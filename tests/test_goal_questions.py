from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

CASES = [
    ("Cách thêm Pattern 2", None, "F4", "menu_patterns"),
    ("Làm sao biết 808 đúng tông", "bass_808", "nốt đích", "pianoroll"),
    ("Chỉnh tông 808", "bass_808", "nốt đích", "pianoroll"),
    ("Chuột thì có tiếng nhưng MIDI thì k có tiếng", None, "Enable", "envsettings_midi"),
    ("Cách làm hi hat roll trap", "groove", "chia", "pianoroll"),
    ("R&B snare đánh sau phách", "groove", "đúng lưới", "pianoroll"),
]


@pytest.mark.parametrize("query,skill,term,source", CASES)
def test_empty_profile(isolated_app: str, query: str, skill: str | None, term: str, source: str) -> None:
    app = AppTest.from_file(isolated_app, default_timeout=25).run()
    app.radio(key="page").set_value("Gia sư sản xuất nhạc").run()
    app.text_input[0].set_value(query).run()
    selected = [x.value for x in app.selectbox if x.label == "Chọn bài để áp dụng"]
    assert selected == ([skill] if skill else [])
    assert term in " ".join(m.value for m in app.markdown)
    assert any(source+".htm" in b.proto.url for b in app.get("link_button"))
    assert app.button(key="goal-retry")
    if skill:
        app.button(key="mentor-preview").click().run()
        assert app.selectbox(key="selected_skill").value == skill
    assert not app.exception


def test_pairs_and_search() -> None:
    from coach.goal_questions import first_action, words
    from coach.studio_search import search

    assert words("KO C♯4 B♭ 100 BPM") == "khong c#4 bb 100 bpm"
    for query, expected in (("808 quá to", "balance"), ("Sao 808 nghe sai tông?", "tune_808"),
                            ("thu midi", "midi_record"), ("xuat MIDI", "midi_export"),
                            ("pattern 2", "pattern"), ("EQ 2", "eq"), ("nó không có tiếng", "clarify"),
                            ("hihat roll", "hat_roll"), ("hi-hat roll", "hat_roll")):
        action = first_action(query)
        assert action and action.intent == expected
        if action.lesson:
            assert search(query, [])[0].key == action.lesson
    assert first_action("dự báo thời tiết") is None


def test_context_retry_reset(isolated_app: str) -> None:
    app = AppTest.from_file(isolated_app, default_timeout=20).run()
    app.radio(key="page").set_value("Gia sư sản xuất nhạc").run()
    app.text_input(key="goal-question").set_value("chuột có tiếng").run()
    app.text_input(key="goal-question").set_value("MIDI").run()
    app.button(key="goal-retry").click().run()
    assert any("quét lại" in m.value for m in app.markdown)
    next(b for b in app.button if b.label == "Xóa ngữ cảnh").click().run()
    assert not app.exception and app.text_input(key="goal-question").value == ""


def test_locked_labels_no_private_text() -> None:
    import sqlite3
    from hashlib import sha256
    from coach.goal_eval import evaluate
    from coach.grading_library import index

    labels = ("question,intent,lesson\n808 không sai tông nhưng quá to,balance,level_balance\n"
              "tạo pattern 5,pattern,\nnó ko có tiếng,clarify,\nzzxxzz,outside,\n"
              "chấm bài này,grade,\nhi hat roll,tune_808,bass_808\n").encode()
    with sqlite3.connect(":memory:") as conn:
        index(conn)
        digest = sha256(labels).hexdigest()
        report = evaluate(conn, labels, digest)
        assert report["counts"]["action"] == [3, 4]
        assert report["failed_lines"] == [7] and "zzxxzz" not in str(report)
        with pytest.raises(ValueError, match="khóa"):
            evaluate(conn, labels+b" ", digest)

@pytest.mark.parametrize("question,expected", [
    ("Tạo Pattern 2 nhưng không muốn nhân bản", "pattern"),
    ("Đừng copy pattern, tạo mới", "pattern"),
    ("Không muốn pattern mới, cần copy Pattern 1", "clone"),
    ("Muốn thu MIDI chứ ko phải xuất MIDI", "midi_record"),
    ("Không muốn ghi MIDI, chỉ muốn export", "midi_export"),
    ("Thu hay xuất MIDI?", "clarify"),
    ("Thử xuất MIDI", "midi_export"),
    ("Không ghi được MIDI", "midi_record"),
    ("MIDI im re, chuột cũng không có tiếng", "mouse_silent"),
    ("Bấm chuột ko nghe", "mouse_silent"),
    ("Chuột vẫn có tiếng nhưng MIDI ko kêu", "midi_input"),
])
def test_negated_or_ambiguous_action(question: str, expected: str) -> None:
    from coach.goal_questions import first_action
    action = first_action(question)
    assert action and action.intent == expected


def test_mouse_silent_followup() -> None:
    from coach.goal_questions import first_action
    action = first_action("chuột cũng ko có tiếng", "midi_input")
    assert action and "WAV" in action.answer and "Enable" not in action.answer

def test_holdout_validates_before_scoring(monkeypatch: pytest.MonkeyPatch) -> None:
    import sqlite3
    from hashlib import sha256
    from coach import goal_eval
    from coach.grading_library import index

    header = "question,intent,lesson,split,family,source_id,section"
    rows = [header, "pattern 1,pattern,,dev,old,,"]
    rows += [f"pattern {i},pattern,,test,new,manual,menu_patterns" for i in range(2,42)]
    rows += [f"ko co tieng {i},clarify,,test,silent,," for i in range(10)]
    rows += [f"zzxxzz{i},outside,,test,other,," for i in range(10)]
    with sqlite3.connect(":memory:") as conn:
        index(conn)

        def run(lines: list[str]) -> dict:
            data = "\n".join(lines).encode()
            return goal_eval.evaluate(conn, data, sha256(data).hexdigest(), independent=True)

        result = run(rows)
        assert result["counts"]["action"] == [40, 40]
        assert result["counts"]["source_top3"] == [40, 40]
        assert result["counts"]["outside"] == result["counts"]["clarify"] == [10, 10]
        assert "zzxxzz" not in str(result)
        monkeypatch.setattr(goal_eval, "respond", lambda *_: pytest.fail("Scored before validation"))
        for bad in (rows[:-1], [header, *rows[2:]],
                    [header, rows[1].replace("old", "new"), *rows[2:]],
                    [header, rows[1].replace("1", "2"), *rows[2:]],
                    [*rows[:-1], rows[-1].replace("outside", "outsdie")],
                    [*rows[:2], rows[2].replace("menu_patterns", "fake"), *rows[3:]]):
            with pytest.raises(ValueError):
                run(bad)

def test_independent_panel_rejects_changed_file_and_clears_report() -> None:
    from hashlib import sha256
    from io import BytesIO
    from unittest.mock import patch

    rows = ["question,intent,lesson,split,family,source_id,section", "pattern 1,pattern,,dev,old,,"]
    rows += [f"pattern {i},pattern,,test,new,manual,playlist" for i in range(2,42)]
    rows += [f"ko co tieng {i},clarify,,test,silent,," for i in range(10)]
    rows += [f"secretxyz{i},outside,,test,other,," for i in range(10)]
    data = "\n".join(rows).encode()
    app = AppTest.from_string("from coach.settings_ui import independent_panel\nindependent_panel()", default_timeout=15)
    with patch("streamlit.file_uploader", return_value=BytesIO(data)):
        app.run()
        assert not app.exception and not app.table
        app.text_input(key="holdout-digest").set_value(sha256(data).hexdigest()).run()
        assert not app.exception and len(app.table) == 1
        assert "40/40" in str(app.table[0].value)
        assert "secretxyz" not in str(app.table[0].value)
    with patch("streamlit.file_uploader", return_value=BytesIO(data+b" ")):
        app.run()
        assert not app.table and "khóa" in app.error[0].value
