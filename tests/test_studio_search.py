from pathlib import Path
from shutil import copyfile

from streamlit.testing.v1 import AppTest

from coach import history
from coach.audio import analyze
from coach.course import import_course
from coach.grade_cases import save_case
from coach.grading_examples import example, examples
from coach.portfolio import Profile, delete_profile, save_profile
from coach.studio_search import Target, local_targets, search


def test_search_orders_and_limits_results_without_creating_a_database(tmp_path: Path) -> None:
    path = tmp_path/"missing.sqlite3"
    assert search("duong di tin hieu", [], local_targets(path))[0].key == "signal_flow"
    assert not path.exists()
    assert not search(" !!! ", ["Audio Analyzer"])
    titles = [f"Đàn {i}" for i in range(30)] + ["Đàn"]
    hits = search("dan", titles)
    assert len(hits) == 12 and hits[0].title == "Đàn"
    assert search("v2 dem", [], [Target("Dự án", "Đêm", "Lịch sử dự án", "Đêm", "V2")])[0].detail == "V2"


def open_first(app: AppTest, query: str) -> None:
    app.text_input(key="studio_query").set_value(query).run()
    next(b for b in app.sidebar.button if b.label == "Mở kết quả").click().run()
    assert not app.exception and not app.error
    assert not app.text_input(key="studio_query").value


def test_late_matches_displace_weaker_results_in_stable_order() -> None:
    # A unique phrase isolates ordering from real lessons beginning with “Đệm”.
    weak = [f"Bản đêm 974 {i}" for i in range(25)]
    prefix = [f"Đêm 974 {i}" for i in range(25)]
    titles = weak + prefix + ["Đêm 974", "ĐÊM 974"]
    assert [hit.title for hit in search("dem 974", titles)] == ["Đêm 974", "ĐÊM 974", *prefix[:10]]
    assert [hit.title for hit in search("dem 974", weak + prefix[:4])] == prefix[:4] + weak[:8]


def test_accompaniment_titles_and_accent_insensitive_search() -> None:
    hits = search("dem", ["Bản đêm", "Đêm"])
    assert [hit.title for hit in hits[:4]] == [
        "Đêm", "Đệm piano bằng hợp âm rải", "Đệm theo ký hiệu hợp âm trên lead sheet", "Bản đêm"]
    for phrase, skill in (("luon ngon cai", "finger_crossing"), ("arpeggio", "broken_chords"),
                          ("lead sheet comping", "lead_sheet_comp"), ("MIDI performance", "keyboard_timing")):
        assert search(phrase, [])[0].key == skill


def test_portfolio_search_before_export_and_after_delete(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    path = tmp_path/"practice.sqlite3"
    save_profile(path, "A", Profile())
    save_profile(path, "Đêm xuân", Profile(objective="Luyện cách xếp bè", files="private.wav"))
    assert not search("private", [], local_targets(path))
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    open_first(app, "dem xuan")
    assert app.radio(key="page").value == "Portfolio"
    assert app.selectbox(key="portfolio_project").value == "Đêm xuân"
    assert app.text_area[0].value == "Luyện cách xếp bè"
    app.checkbox(key="portfolio_create").check().run()
    open_first(app, "portfolio dem xuan")
    assert not app.checkbox(key="portfolio_create").value
    assert app.selectbox(key="portfolio_project").value == "Đêm xuân"
    delete_profile(path, "Đêm xuân")
    assert not search("dem xuan", [], local_targets(path))


def test_search_routes_to_skills_grades_and_local_history(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    path = tmp_path/"practice.sqlite3"
    import_course(path, "lesson,skill,resource,due\nBài riêng,gain_staging,,")
    _, a, b, _ = example("selection")
    history.save(path, "Đêm hè", "Đầu", analyze(a))
    history.save(path, "Đêm hè", "Cuối", analyze(b))
    with history.database(path) as conn:
        cases = examples(conn)
        for take in ("Bản trước", "Bản sau"):
            save_case(conn, dict(cases[0], project="Phối khí", take=take, provenance="self-produced"))
        save_case(conn, dict(cases[-1], project="Tổng hợp", take="Mẫu ẩn"))
    assert not search("mau an", [], local_targets(path))
    app = AppTest.from_file(str(entry), default_timeout=30).run()
    app.text_input(key="studio_query").set_value("khongcoketqua").run()
    assert not app.sidebar.button
    assert any("Chưa có kết quả" in row.value for row in app.sidebar.caption)
    open_first(app, "bai rieng")
    assert app.selectbox(key="selected_skill").value == "gain_staging"
    open_first(app, "duong di tin hieu")
    assert app.selectbox(key="selected_skill").value == "signal_flow"
    open_first(app, "chon am cho be chinh")
    assert app.selectbox(key="grading_skill").value == "selection"
    open_first(app, "dem he dau")
    assert app.selectbox(key="history_version").value == "Đầu"
    open_first(app, "phoi khi ban truoc")
    assert app.selectbox(key="history_take").value["take"] == "Bản trước"
    open_first(app, "phoi khi ban sau")
    assert app.selectbox(key="history_take").value["take"] == "Bản sau"
    open_first(app, "tong quan")
    assert app.radio(key="page").value == "Tổng quan"
