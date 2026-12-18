from pathlib import Path
from shutil import copyfile
import sqlite3
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from coach.curriculum import SKILLS
from coach.lesson_search import TERMS, lesson_matches, load_terms
from coach.studio_search import search


@pytest.mark.parametrize("query,expected", [
    ("Toi muon thu de-essing", "de_essing"),
    ("làm sao giảm âm xì", "de_essing"),
    ("tăng độ rộng stereo", "stereo_width"),
    ("HOW to compare true peak and loudness", "intersample_peak"),
    ("Piano Improvisation", "improvisation"),
    ("cho em hoi ve SAMPLE LICENSING", "sample_terms"),
    ("cách ghi credit", "song_credits"),
    ("mic placement", "mic_placement"),
    ("cách kiểm tra đỉnh nội suy", "intersample_peak"),
    ("vocal EQ", "vocal_eq"),
    ("808 tuning", "bass_808"),
    ("how to use side-chain", "sidechain"),
    ("Học chord substitution", "substitution"),
    ("hướng dẫn export formats", "export_qc"),
])
def test_bilingual_phrase_routing(query: str, expected: str) -> None:
    assert lesson_matches(query)[0] == expected
    assert any(hit.key == expected for hit in search(query, []))


def test_full_catalog_and_unknown_phrases(tmp_path: Path) -> None:
    assert len(TERMS) == len(SKILLS)
    for skill in SKILLS:
        assert lesson_matches(skill.title)[0] == skill.id
        assert len(TERMS[skill.id]) >= 2
    for query in ("", "đặt vé tàu", "microscope", "EQ12345", "sidechainsaw", "tôi thích bóng đá"):
        assert not lesson_matches(query)
    bad = tmp_path / "terms.tsv"
    bad.write_text("skill\tterms\npulse\t\n", encoding="utf8")
    with pytest.raises(ValueError):
        load_terms(bad)


def test_mentor_can_still_open_lesson_when_index_unavailable(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Gia sư sản xuất nhạc").run()
    with patch("coach.mentor_ui.ensure_index", side_effect=sqlite3.OperationalError("no FTS")), \
            patch("coach.tutor.LocalOllama._post", side_effect=AssertionError("Unexpected inference")):
        next(x for x in app.text_input if x.label == "Bạn muốn luyện điều gì?").set_value("sample licensing").run()
        assert app.warning and not app.exception
        assert next(s for s in app.selectbox if s.label == "Chọn bài để áp dụng").value == "sample_terms"
        app.button(key="mentor-preview").click().run()
    assert app.selectbox(key="selected_skill").value == "sample_terms"
    assert app.get("audio") and not app.exception
