from pathlib import Path
from streamlit.testing.v1 import AppTest
from coach.studio_ui import GROUPS
from coach.progress import LessonProgress, save_progress


def test_navigation_and_sample(isolated_app: str) -> None:
    pages = [page for group in GROUPS.values() for page in group]
    assert len(GROUPS) == 5 and len(set(pages)) == len(pages) == 20
    app = AppTest.from_file(isolated_app, default_timeout=20).run()
    assert app.radio(key="page").value == "Phòng học"
    assert app.get("iframe") and not app.exception
    assert all(any(title in h.value for h in app.sidebar.subheader) for title in GROUPS)
    app.button(key="studio-page-Cây kỹ năng").click().run()
    assert app.radio(key="page").value == "Cây kỹ năng"
    assert not app.exception


def test_resume_saved_lesson(isolated_app: str) -> None:
    save_progress(Path(isolated_app).with_name("practice.sqlite3"), "bass_808", LessonProgress(True))
    app = AppTest.from_file(isolated_app, default_timeout=20).run()
    app.button(key="studio-resume").click().run()
    assert app.selectbox(key="selected_skill").value == "bass_808"
    assert not app.exception


def test_resume_most_recent_edit_from_legacy_library(isolated_app: str) -> None:
    import sqlite3
    from coach.progress import load_progress

    path = Path(isolated_app).with_name("practice.sqlite3")
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE lesson_progress(skill TEXT PRIMARY KEY, studied, practiced, reviewed, resources, evidence)")
        db.execute("INSERT INTO lesson_progress VALUES ('pulse',1,0,0,'','note')")
    assert load_progress(path)["pulse"].evidence == "note"
    save_progress(path, "bass_808", LessonProgress(True))
    save_progress(path, "pulse", LessonProgress(True, True, evidence="note"))
    assert next(iter(load_progress(path))) == "pulse"
    app = AppTest.from_file(isolated_app, default_timeout=20).run()
    assert any("Cập nhật" in cap.value and "UTC" in cap.value for cap in app.caption)
    app.button(key="studio-resume").click().run()
    assert app.selectbox(key="selected_skill").value == "pulse"


def test_direct_question_does_not_overwrite_profile(isolated_app: str) -> None:
    from coach.first_session import save_session, load_session
    path = Path(isolated_app).with_name("practice.sqlite3")
    save_session(path, {"short":"học piano"})
    app = AppTest.from_file(isolated_app, default_timeout=25).run()
    app.text_input(key="quick-question").set_value("Sao 808 nghe sai tông?")
    next(b for b in app.button if b.label == "Tìm cách xử lý").click().run()
    assert app.text_input(key="goal-question").value == "Sao 808 nghe sai tông?"
    assert any(s.value == "bass_808" for s in app.selectbox)
    assert load_session(path) == {"short":"học piano"}
    assert not app.exception


def test_latest_decision_ignores_synthetic_and_reopens_take(isolated_app: str) -> None:
    import json
    from coach.grading_examples import examples
    from coach.history import database
    from coach.grade_cases import stored

    path = Path(isolated_app).with_name("practice.sqlite3")
    with database(path) as db:
        stored(db)
        case = next(c for c in examples(db) if c.get("revision"))
        for source, project in (("self-produced","Current"), ("synthetic","Lab")):
            case.update(project=project, provenance=source, reflection="Review kick")
            case["revision"]["choice"] = "Giữ A"
            db.execute("INSERT INTO grade_cases VALUES (?,?,?)", (project,case["take"], json.dumps(case)))
    app = AppTest.from_file(isolated_app, default_timeout=25).run()
    app.button(key="last-decision").click().run()
    assert app.selectbox(key="history_project").value == "Current"
    assert app.selectbox(key="history_take").value["take"] == case["take"]
    assert any(t.value == "Review kick" for t in app.text)
    assert not app.exception


def test_room_opens_lesson_and_reuses_progress(isolated_app: str) -> None:
    from coach.progress import load_progress
    db = Path(isolated_app).with_name("practice.sqlite3")
    app = AppTest.from_file(isolated_app, default_timeout=30).run()
    app.button(key="explore-groove").click().run()
    assert app.selectbox(key="selected_skill").value == "groove"
    assert not app.exception
    next(c for c in app.checkbox if c.label == "Đã học phần kiến thức").check()
    app.button(key="FormSubmitter:practice_groove-Lưu tiến độ").click().run()
    assert load_progress(db)["groove"].steps == 1
    app.button(key="after-save-home").click().run()
    assert app.button(key="studio-resume").label == "Học tiếp"
    app.button(key="studio-resume").click().run()
    assert app.selectbox(key="selected_skill").value == "groove" and not app.exception


def test_daily_comparison_feedback_does_not_complete_lessons(isolated_app: str) -> None:
    from coach.progress import load_progress
    app = AppTest.from_file(isolated_app, default_timeout=30).run()
    results = []
    for answer in ("A", "B"):
        app.button(key=f"answer-{answer}").click().run()
        assert not app.exception
        results.append(bool(app.success))
    assert sum(results) == 1
    assert not load_progress(Path(isolated_app).with_name("practice.sqlite3"))
    app.button(key="home-ear").click().run()
    assert app.radio(key="page").value == "Luyện tai" and not app.exception


def test_completed_learner_has_practical_exit() -> None:
    from coach.learning_home import choose_lesson
    assert choose_lesson({"pulse": LessonProgress(True, True, True)}, []) is None
    assert choose_lesson({}, ["groove", "pulse"]) == "groove"


def test_listening_preview_keeps_same_envelope_after_swapping_takes() -> None:
    import json
    import re
    from coach.ab_player import wav_loop_html
    from coach.starter_project import starter_audio

    def peaks(a: bytes, b: bytes) -> list[float]:
        rendered = wav_loop_html(a, b, waveform=True)
        return json.loads(re.search(r'data-peaks="(.*?)"', rendered).group(1))

    original, revised = starter_audio(False), starter_audio(True)
    envelope = peaks(original, revised)
    assert envelope == peaks(revised, original)
    assert max(envelope) > max(peaks(revised, revised))
    assert 'data-peaks="' not in wav_loop_html(original, revised)


def test_room_credits_only_minutes_for_resumed_lesson(isolated_app: str) -> None:
    from datetime import datetime
    from coach.lesson_checks import CHECKS
    from coach.weekly import LOCAL_ZONE, add_minutes

    db = Path(isolated_app).with_name("practice.sqlite3")
    save_progress(db, "signal_flow", LessonProgress(True))
    today = datetime.now(LOCAL_ZONE).date()
    add_minutes(db, today, 5, None, skill="signal_flow")
    add_minutes(db, today, 3, 5)
    app = AppTest.from_file(isolated_app, default_timeout=25).run()
    remaining = CHECKS["signal_flow"].minutes - 5
    assert not app.exception
    assert any(f"Còn khoảng {remaining} phút" in block.proto.body for block in app.get("html"))
