from copy import deepcopy
import base64
import json
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.ab_player import loop_html
from coach.grade_cases import digest, make_case, partition, save_case, stored, training_rows, validate
from coach.grading import grade
from coach.grading_library import CATALOG, citation, index, retrieve
from coach.history import database

from coach.grading_examples import example, examples


def test_ab_stops_at_marked_end() -> None:
    _, a, b, _ = example("lowend")
    first,second = analyze(a),analyze(b)
    player = loop_html(first,second,.5,(0.,0.),end=1.)
    clips = json.loads(player.split("const clips = ")[1].split(";")[0])
    for clip in clips:
        with sf.SoundFile(BytesIO(base64.b64decode(clip))) as media:
            assert media.frames == media.samplerate//2
    with pytest.raises(ValueError):
        loop_html(first,second,1.,(0.,0.),end=2.1)



def test_synthetic_holdout(tmp_path: Path) -> None:
    with database(tmp_path/"test.db") as conn:
        cases = examples(conn)
        assert len(cases) == 7 and {c["split"] for c in cases} == {"test"}
        for c in cases:
            g = c["grade"]
            assert (g["window_s"] is not None) == (c["take"] == "context")
            assert len({s["author"] for s in g["sources"]}) == 2
            if c["take"] == "mix-only":
                assert "Chưa đủ dữ liệu" in g["priority"]
            if c["take"] == "separated":
                assert "Giữ cân bằng hiện tại" in g["priority"] and "shared_band" not in g["measurements"]


@pytest.mark.parametrize("skill",["arrangement","pocket","lowend"])
def test_end_to_end(tmp_path: Path, skill: str) -> None:
    task,a,b,stems = example(skill)
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py",entry)
    files = {"grade_a":a,"grade_b":b,**{"grade_stem_"+k:v for k,v in stems.items()}}
    def uploader(*args, key=None, **kwargs):
        return BytesIO(files[key]) if key in files else None
    with patch("streamlit.file_uploader",side_effect=uploader):
        app = AppTest.from_file(str(entry),default_timeout=30).run()
        app.radio(key="page").set_value("Chấm bài sản xuất").run()
        app.selectbox[0].set_value(skill).run()
        app.multiselect[0].set_value(task.genres)
        app.text_input(key="goal_"+skill).set_value(task.goal)
        app.checkbox[0].check().run()
        for widget,value in zip(app.number_input,task.sections or (task.bpm,task.origin)):
            widget.set_value(value)
        app.run()
        app.checkbox[-1].check().run()
        next(w for w in app.radio if w.label=="Sau khi nghe A/B").set_value("Giữ A")
        app.text_area[-1].set_value("A gần mục tiêu hơn")
        if skill == "arrangement":
            next(w for w in app.checkbox if w.label=="B giữ nguyên các mốc verse và chorus").check()
        for label,value in [("Dự án","project"),("Bài gốc",skill),("Tên lượt so sánh","01")]:
            next(w for w in app.text_input if w.label==label).set_value(value)
        app.run()
        next(w for w in app.button if w.label=="Lưu ca trên máy").click().run()
        assert not app.exception and not app.error
        assert app.get("download_button") and app.get("iframe")
    with database(tmp_path/"practice.sqlite3") as conn:
        case, = stored(conn)
        validate([case])
        result = case["grade"]
        m = result["measurements"]
        assert case["revision"]["sha256"] == digest(b)
        assert case["revision"]["choice"] == "Giữ A" and case["reflection"] == "A gần mục tiêu hơn"
        assert case["revision"]["loop_s"] == result["window_s"]
        assert all(s["skill"]==skill and "#" in citation(s) for s in result["sources"])
        assert result["action"] and result["check"] and result["limitation"]
        if skill == "arrangement":
            assert case["revision"]["section_rms"]["verse_rms"] < m["verse_rms"]
            assert m["chorus_rms"]/m["verse_rms"] == pytest.approx(2,abs=.002)
            assert result["window_s"] == [1,2]
        elif skill == "pocket":
            assert m["median_ms"] == pytest.approx(30,abs=10)
            assert result["window_s"][0] == pytest.approx(.03,abs=.01)
        else:
            assert result["window_s"] == [.5,1.]
            assert m["shared_band"] == "20–60 Hz"


def test_rebuild_and_rights(tmp_path: Path) -> None:
    with database(tmp_path/"test.db") as conn:
        index(conn)
        index(conn)
        for q,expected in [("điệp khúc","arrangement"),("sau nhịp","pocket"),("đuôi bass","lowend")]:
            assert retrieve(conn,q)[0]["skill"] == expected
        bad = tmp_path/"bad.tsv"
        bad.write_text(CATALOG.read_text(encoding="utf-8").replace("editorial-note-only","transcript",1),encoding="utf-8")
        with pytest.raises(ValueError):
            index(conn,bad)
        assert retrieve(conn,"điệp khúc")


def test_vietnamese_retrieval_regressions(tmp_path: Path) -> None:
    targets = {"điệp khúc nghe vẫn ngang":"pop-contrast", "bass hơi kéo nhịp":"rb-pino",
               "kick bị chìm":"trap-potila", "diep khuc":"pop-contrast", "sau nhip":"rb-pino",
               "duoi bass":"trap-splice", "lời hát bị chìm":"rb-earned","độ trễ của bè":"rb-toledo"}
    with database(tmp_path/"test.db") as conn:
        index(conn)
        for query,expected in targets.items():
            assert expected in [r["id"] for r in retrieve(conn,query,limit=3)]
        assert not retrieve(conn,"màu sắc của bầu trời")
        assert [s["id"] for s in retrieve(conn,"đuôi bass")] == [s["id"] for s in retrieve(conn,"duoi bass")]


def test_abstention_and_dataset(tmp_path: Path) -> None:
    with database(tmp_path/"test.db") as conn:
        index(conn)
        for skill in ("arrangement","pocket","lowend"):
            task,a,_,_ = example(skill)
            task.sections = ()
            result = grade(conn,analyze(a),task)
            assert result["window_s"] is None and "Chưa đủ dữ liệu" in result["priority"]
        case = make_case("work","project","A",task,result,{"mix":digest(a)},None,"","synthetic")
        save_case(conn,case)
        save_case(conn,case)
        assert len(stored(conn)) == 1 and not list(training_rows([case]))
        clone = dict(case,project="remix",original_work="other",split=partition("other"))
        with pytest.raises(ValueError):
            validate([case,clone])
        with pytest.raises(ValueError):
            validate([case,case])
        broken = deepcopy(case)
        broken["grade"]["sources"][0]["section"] = "unverified"
        with pytest.raises(ValueError):
            validate([broken])
        misplaced = dict(case,split="validation" if case["split"]=="train" else "train")
        with pytest.raises(ValueError):
            validate([misplaced])
        approved = deepcopy(case)
        approved.update(rights="training-authorized",review="approved",reviewers=["fixture reviewer"])
        with pytest.raises(ValueError):
            list(training_rows([approved]))
        approved["rights_basis"] = "Test fixture permission"
        exported, = training_rows([approved],approved["split"])
        assert not list(training_rows([approved],"train" if approved["split"] != "train" else "test"))
        assert "note" not in exported["grade"]["sources"][0]

