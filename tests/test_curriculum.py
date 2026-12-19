from streamlit.testing.v1 import AppTest
from pathlib import Path
from shutil import copyfile

from coach.curriculum import SKILLS


def test_catalog_has_unique_ids_and_reachable_prerequisites():
    seen = set()
    for skill in SKILLS:
        assert skill.id not in seen
        assert set(skill.prerequisites) <= seen
        assert all((skill.objective, skill.assignment, skill.assessment))
        seen.add(skill.id)


def test_navigate_branches_and_prerequisites(tmp_path):
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.radio[0].set_value("Cây kỹ năng").run()
    assert app.subheader[0].value == "Đường đi tín hiệu"
    assert app.button(key="priority_signal_flow")
    app.button(key="open_spectrum").click().run()
    app.button(key="open_eq").click().run()
    assert app.subheader[0].value == "EQ trong bản phối"
    assert {item.key for item in app.button if (item.key or "").startswith("open_")} == {
        "open_spectrum", "open_level_balance", "open_demo_qc", "open_vocal_eq"
    }
    app.button(key="open_vocal_eq").click().run()
    assert app.selectbox(key="selected_skill").value == "vocal_eq"
    assert app.button(key="open_vocal_comp")
    app.button(key="open_eq").click().run()
    app.button(key="open_level_balance").click().run()
    assert app.selectbox[0].value == "level_balance"
    app.button(key="priority_signal_flow").click().run()
    assert app.selectbox[0].value == "signal_flow"
    assert not app.exception
