from copy import deepcopy
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.grade_cases import digest, make_case, partition, save_case, stored, training_rows, validate
from coach.grading import Exercise, grade
from coach.grading_library import CATALOG, citation, index, retrieve
from coach.history import database

RATE = 16000


def wav(signal: np.ndarray) -> bytes:
    buffer = BytesIO()
    sf.write(buffer, np.column_stack([signal,signal]), RATE, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


def example(skill: str) -> tuple[Exercise, bytes, bytes, dict[str,bytes]]:
    t = np.arange(2*RATE)/RATE
    tone = np.sin(2*np.pi*220*t)
    if skill == "arrangement":
        task = Exercise(skill,["Pop ballad"],"Nhận ra chorus","Arrangement",sections=(0.,1.,1.,2.))
        return task,wav(tone*np.where(t<1,.1,.2)),wav(tone*np.where(t<1,.07,.2)),{}
    if skill == "pocket":
        task = Exercise(skill,["Pop R&B"],"Giữ cảm giác sau nhịp","Demo",bpm=120,origin=0.,aligned=True)
        pulse = .22*tone*((t-.03)%.5 < .05)
        backing = .03*np.sin(2*np.pi*330*t)
        return task,wav(pulse+backing),wav(.22*tone*((t-.01)%.5<.05)+backing),{"pulse":wav(pulse)}
    task = Exercise(skill,["Melodic trap"],"Nghe attack kick trên đuôi 808","Mix",aligned=True)
    kick = .2*np.sin(2*np.pi*48*t)*((t>=.5)&(t<1))
    bass = .15*np.sin(2*np.pi*53*t)
    return task,wav(kick+bass),wav(kick+.8*bass),{"kick":wav(kick),"808":wav(bass)}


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
        app.checkbox[-1].check()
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
        assert all(s["skill"]==skill and "#" in citation(s) for s in result["sources"])
        assert result["action"] and result["check"] and result["limitation"]
        if skill == "arrangement":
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
        approved = deepcopy(case)
        approved.update(rights="training-authorized",review="approved",reviewers=["fixture reviewer"])
        exported, = training_rows([approved])
        assert "note" not in exported["grade"]["sources"][0]

