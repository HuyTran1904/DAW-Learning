from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

from coach.ear_round import next_question, plan
from coach.ear_training import CHOICES, attempts, make_trial, record
from coach.history import database
from coach.imitation import PITCH


def test_schedule_and_separate_performance(tmp_path: Path) -> None:
    path = tmp_path / "study.db"
    today = date(2026, 12, 17)
    assert plan(path, today) == plan(path, today)
    for topic in (PITCH, "Swing", "Chia phách", "Cao độ"):
        record(path, topic, 0, 0, 0, 1)
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved='2026-12-14 00:00:00'")
        conn.execute("UPDATE ear_attempts SET saved='2026-12-16 17:00:00' WHERE topic='Cao độ'")
        conn.execute("UPDATE ear_attempts SET saved='2026-12-15 00:00:00' WHERE topic='Swing'")
    items = plan(path, today)
    assert [r.topic for r in items[:3]] == ["Chia phách", "Swing", "Cao độ"]
    assert "15/12" in items[0].reason and "sai" in items[2].reason
    assert len({r.topic for r in items}) == 5 and all(r.topic in CHOICES for r in items)
    for i in range(1, 4):
        record(path, "Swing", i, 0, 1, 1)
    assert next_question(path, "Swing").level == 1
    assert next_question(path, "Swing").index == 4


def test_five_answers_and_retry(tmp_path: Path) -> None:
    path = tmp_path / "ear.db"
    app = AppTest.from_string(f"""
from pathlib import Path
from coach.ear_training_ui import ear_page
ear_page(Path({str(path)!r}))
""").run()
    app.selectbox(key="ear_topic").set_value("Ôn xen kẽ 5 câu").run()
    items = app.session_state["ear_plan"]
    app.button[0].click().run()
    assert app.info and not attempts(path, items[0].topic)
    for i, item in enumerate(items):
        assert not app.exception and app.radio[0].value is None
        correct = make_trial(item.topic, 0, 0).correct
        answer = 1 - correct if i == 0 else correct
        app.radio[0].set_value(CHOICES[item.topic][answer])
        app.button[0].click().run()
        assert not app.exception and not app.radio
        assert attempts(path, item.topic) == [(0, answer, correct)]
        app.run()
        assert len(attempts(path, item.topic)) == 1
        app.button[0].click().run()
    assert "4/5" in app.subheader[0].value
    next(b for b in app.button if b.label.startswith("Luyện lại")).click().run()
    assert not app.exception and app.selectbox(key="ear_topic").value == items[0].topic
    assert "Câu 2" in app.subheader[0].value
    next(c for c in app.checkbox if c.label.startswith("Nghe mẫu gốc")).check().run()
    assert not app.exception and any("Nghe lại không ghi điểm" in c.value for c in app.caption)
    assert len(attempts(path, items[0].topic)) == 1


def test_comparison_uses_same_seed_and_distinct_choices() -> None:
    import pytest
    from coach.ear_training import contrast_example, trial_choices
    for topic in CHOICES:
        for level in range(3):
            actual = make_trial(topic, 2, level)
            choices = trial_choices(topic, level)
            examples = [contrast_example(topic, 2, level, i) for i in range(len(choices))]
            assert examples[actual.correct] == actual
            assert len({ex.audio for ex in examples}) == len(choices), (topic, level)
            with pytest.raises(ValueError):
                contrast_example(topic, 2, level, len(choices))


def test_confusions_keep_level_direction_and_opportunities() -> None:
    from coach.ear_round import Confusion, confusions
    history = {i: (0, 1, 0) for i in range(24)}
    history.update({21: (0, 0, 0), 22: (0, 0, 1), 23: (1, 1, 0)})
    assert confusions(history) == [
        Confusion(0, 1, 0, 17, 18, 20),
        Confusion(1, 1, 0, 1, 1, 23),
        Confusion(0, 0, 1, 1, 1, 22),
    ]
