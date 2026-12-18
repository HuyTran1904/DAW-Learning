from copy import deepcopy
import base64
import json
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch
from zipfile import ZipFile

import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.ab_player import loop_html
from coach.grade_cases import digest, make_case, partition, save_case, stored, training_rows, validate
from coach.grading import GENRES, RUBRICS, grade, recheck_stems
from coach.genre_checks import genre_groups, listening_checks
from coach.grading_library import CATALOG, citation, index, retrieve
from coach.history import database

from coach.grading_examples import example, examples, practice_files, contains_example, revision_stems
from coach.midi_reference import audition, octave_example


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



def test_genre_prompts_cover_every_rubric() -> None:
    assert all(genre_groups([tag]) for tag in GENRES)
    assert genre_groups(["Ballad"]) == ["Ballad"]
    assert genre_groups(["V-Pop", "Pop ballad", "Trap Soul"]) == ["Ballad", "Pop", "R&B", "Trap"]
    assert genre_groups(["Unknown"]) == []
    prompts = [prompt for skill in RUBRICS for prompt in listening_checks(skill, GENRES).values()]
    assert len(set(prompts)) == len(RUBRICS)*4


def test_genre_changes_listening_task_only(tmp_path: Path) -> None:
    task, a, _, stems = example("design")
    task.stems = {role: analyze(wav) for role, wav in stems.items()}
    with database(tmp_path/"test.db") as conn:
        index(conn)
        mix = analyze(a)
        pop = grade(conn, mix, task)
        task.genres = ["Trap Soul"]
        trap = grade(conn, mix, task)
        assert set(pop["genre_checks"]) == {"Pop"}
        assert set(trap["genre_checks"]) == {"Trap", "R&B"}
        for field in ("measurements", "priority", "window_s", "confidence"):
            assert pop[field] == trap[field]


def test_synthetic_holdout(tmp_path: Path) -> None:
    with database(tmp_path/"test.db") as conn:
        cases = examples(conn)
        legacy = deepcopy(cases[0])
        legacy["grade"].pop("confidence")
        legacy["grade"].pop("genre_checks")
        validate([legacy])
        invalid = deepcopy(cases[0])
        invalid["grade"]["genre_checks"] = {"Unknown": "abc"}
        with pytest.raises(ValueError, match="thể loại"):
            validate([invalid])
        assert len(cases) == 19 and {c["split"] for c in cases} == {"test"}
        for c in cases:
            g = c["grade"]
            assert (g["window_s"] is not None) == (c["take"] == "context")
            assert len({s["author"] for s in g["sources"]}) == 2
            if c["take"] == "context":
                assert sorted(g["genre_checks"]) == c["genre_groups"] != []
                expected = "Ước lượng" if c["skill"] in ("pocket","voicing","melody","mastering") else "Đo trực tiếp"
                assert g["confidence"].startswith(expected)
            else:
                assert not g["genre_checks"]
            if c["take"] == "mix-only":
                assert g["confidence"].startswith("Chưa đủ")
                assert "Chưa đủ dữ liệu" in g["priority"]
            if c["take"] == "separated":
                assert g["confidence"].startswith("Không phát hiện")
                assert "Giữ cân bằng hiện tại" in g["priority"] and "shared_band" not in g["measurements"]


@pytest.mark.parametrize("skill",["arrangement","pocket","lowend","vocal","voicing","melody","mastering","mixing","selection","design"])
def test_end_to_end(tmp_path: Path, skill: str) -> None:
    task,a,b,stems = example(skill)
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py",entry)
    files = {"grade_a":a,"grade_b":b,**{"grade_stem_"+k:v for k,v in stems.items()}}
    if skill == "melody":
        files["grade_midi"] = octave_example()
    def uploader(*args, key=None, **kwargs):
        if key and key.startswith("revision-"):
            return BytesIO(revision_stems(skill)[key.split("-")[1]])
        return BytesIO(files[key]) if key in files else None
    with patch("streamlit.file_uploader",side_effect=uploader):
        app = AppTest.from_file(str(entry),default_timeout=30).run()
        app.radio(key="page").set_value("Chấm bài sản xuất").run()
        app.selectbox[0].set_value(skill).run()
        app.multiselect[0].set_value(task.genres)
        app.text_input(key="goal_"+skill).set_value(task.goal)
        app.checkbox[0].check().run()
        for widget,value in zip(app.number_input,(0.,) if skill in ("selection","design") else (task.chord_start,) if skill=="voicing" else task.sections or (task.bpm,task.origin)):
            widget.set_value(value)
        app.run()
        app.checkbox[-1].check().run()
        if skill in ("vocal","voicing","melody","selection","design","lowend","pocket"):
            next(w for w in app.checkbox if w.label=="Đo lại stem B tại mốc A").check().run()
            next(w for w in app.checkbox if w.label=="Các stem B cùng vùng xuất với mix B").check().run()
        next(w for w in app.radio if w.label=="Sau khi nghe A/B").set_value("Giữ A")
        app.text_area[-1].set_value("A gần mục tiêu hơn")
        if skill == "arrangement":
            for region, span in (("Verse", "0.000–1.000 s"), ("Chorus", "1.000–2.000 s"),
                                 ("Qua đầu chorus", "0.000–2.000 s")):
                next(w for w in app.radio if w.label=="Vùng nghe A/B").set_value(region).run()
                assert not app.exception and any(span in item.value for item in app.caption)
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
        assert case["provenance"] == "synthetic"
        assert any(c.value.startswith("Độ tin cậy") for c in app.caption)
        assert result["genre_checks"] == listening_checks(skill, task.genres)
        if skill in ("vocal", "voicing", "melody", "selection", "design", "lowend", "pocket"):
            broken = deepcopy(case)
            broken["revision"]["stem_recheck"]["measurements"]["window_s"] = [0., .1]
            with pytest.raises(ValueError, match="cùng mốc"):
                validate([broken])
            app.radio(key="page").set_value("Lịch sử dự án").run()
            next(w for w in app.checkbox if w.label=="Hiện cả bài thực hành tổng hợp").check().run()
            assert not app.exception
            assert any(c.value.startswith("Độ tin cậy") for c in app.caption)
            assert any("Đo cùng đoạn" in c.value for c in app.caption)
        with ZipFile(BytesIO(practice_files(skill)[0])) as archive:
            assert archive.read("A.wav") == a and archive.read("B.wav") == b
            if skill == "melody":
                assert digest(archive.read("reference.mid")) == case["inputs"]["midi"]
            for role, stem in stems.items():
                assert archive.read(role+".wav") == stem
                assert contains_example({digest(stem)})
        m = result["measurements"]
        if skill == "lowend":
            other = case["revision"]["stem_recheck"]["measurements"]
            assert other["window_s"] == [.5, 1.]
            assert other["bass_minus_kick_db"] - m["bass_minus_kick_db"] == pytest.approx(-1.938, abs=.01)
            broken = deepcopy(case)
            broken["revision"]["stem_recheck"]["measurements"]["bass_minus_kick_db"] = 0
            with pytest.raises(ValueError, match="kick"):
                validate([broken])
        assert case["revision"]["sha256"] == digest(b)
        assert case["revision"]["choice"] == "Giữ A" and case["reflection"] == "A gần mục tiêu hơn"
        assert case["revision"]["loop_s"] == m.get("transition_s", result["window_s"])
        if skill == "melody":
            assert {s["id"] for s in result["sources"]} == {"fl-piano","pop-contrast"}
        else:
            assert all(s["skill"]==skill and "#" in citation(s) for s in result["sources"])
        assert result["action"] and result["check"] and result["limitation"]
        if skill in ("selection", "design"):
            assert result["window_s"] == [0., .5]
            other = case["revision"]["stem_recheck"]["measurements"]
            key, expected = ("upper_share_pct", [20, 50]) if skill == "selection" else ("tail_db", [-6.02, -12.04])
            assert [m[key], other[key]] == pytest.approx(expected, abs=.01)
            broken = deepcopy(case)
            broken["revision"]["stem_recheck"]["measurements"][key] = 101
            with pytest.raises(ValueError):
                validate([broken])
        elif skill == "mixing":
            assert result["window_s"] == [.5,1.]
            assert m["mono_check"]["mono_delta_db"] == pytest.approx(-6.99,abs=.01)
            assert case["revision"]["measurements"]["mono_check"]["mono_delta_db"] == pytest.approx(0)
            broken = deepcopy(case)
            broken["revision"]["measurements"]["mono_check"]["window_s"] = [0,.5]
            with pytest.raises(ValueError, match="mono"):
                validate([broken])
            app.radio(key="page").set_value("Lịch sử dự án").run()
            next(w for w in app.checkbox if w.label=="Hiện cả bài thực hành tổng hợp").check().run()
            assert not app.exception and any("Bản B cùng mốc" in c.value for c in app.text)
        elif skill == "mastering":
            assert m["Sample peak (dBFS)"] < 0 < m["peak_4x_dbfs"]
            assert m["peak_4x_dbfs"] == pytest.approx(.984, abs=.05)
            assert m["peak_4x_s"] == pytest.approx(1.1, abs=.001)
            assert case["revision"]["measurements"]["peak_4x_dbfs"] == pytest.approx(-1.938, abs=.05)
            assert {s["id"] for s in result["sources"]} == {"itu-1770","fl-limiter"}
            app.radio(key="page").set_value("Lịch sử dự án").run()
            next(w for w in app.checkbox if w.label=="Hiện cả bài thực hành tổng hợp").check().run()
            assert not app.exception
            assert app.dataframe[0].value.iloc[1]["B"] < 0
        elif skill == "arrangement":
            assert case["revision"]["section_rms"]["verse_rms"] < m["verse_rms"]
            assert m["chorus_rms"]/m["verse_rms"] == pytest.approx(2,abs=.002)
            assert result["window_s"] == [1,2]
            assert m["transition_s"] == [0,2]
            assert any("+3.10 dB" in entry.value for entry in app.markdown)
            broken = deepcopy(case)
            broken["revision"]["section_rms"]["verse_rms"] = -1
            with pytest.raises(ValueError, match="RMS"):
                validate([broken])
            app.radio(key="page").set_value("Lịch sử dự án").run()
            next(w for w in app.checkbox if w.label=="Hiện cả bài thực hành tổng hợp").check().run()
            assert not app.exception and any("+3.10 dB" in entry.value for entry in app.markdown)
        elif skill == "pocket":
            assert m["median_ms"] == pytest.approx(30,abs=10)
            assert result["window_s"] == [0., 1.25]
            other = case["revision"]["stem_recheck"]["measurements"]
            assert other["beats_s"] == m["beats_s"] == [0., .5, 1.]
            assert other["errors_ms"] == pytest.approx([10]*3, abs=1)
            assert m["window_median_ms"] - other["window_median_ms"] == pytest.approx(20)
            broken = deepcopy(case)
            broken["revision"]["stem_recheck"]["measurements"]["errors_ms"][0] += 1
            with pytest.raises(ValueError, match="lưới phách"):
                validate([broken])
        elif skill == "melody":
            assert result["window_s"] == [2.25,4.25]
            assert m["midi"] == 69 and m["usable_notes"] == 2
            assert m["median_cents"] == pytest.approx(100, abs=4)
            other = case["revision"]["stem_recheck"]["measurements"]
            assert other["median_cents"] == pytest.approx(0, abs=4)
            assert other["within_50_cents_pct"] > 95
            broken = deepcopy(case)
            broken["revision"]["stem_recheck"]["measurements"]["midi"] = 68
            with pytest.raises(ValueError, match="cùng nốt"):
                validate([broken])
        elif skill == "vocal":
            assert result["window_s"] == [.5, 1.]
            assert m["double_minus_lead_db"] == pytest.approx(-6.02, abs=.01)
            assert case["revision"]["stem_recheck"]["measurements"]["double_minus_lead_db"] == pytest.approx(-7.96, abs=.01)
        elif skill == "voicing":
            assert result["window_s"] == [0., 1.]
            assert m["chord_midi"] == [60, 64, 67] and m["span_semitones"] == 7
            assert case["revision"]["stem_recheck"]["measurements"]["chord_midi"] == [60,67,76]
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


def test_melody_rejects_sparse_unaligned_and_unsupported_notes(tmp_path: Path) -> None:
    task, a, b, files = example("melody")
    stem = analyze(files["solo"])
    task.stems = {"solo":stem}
    with database(tmp_path/"test.db") as conn:
        index(conn)
        task.aligned = False
        assert grade(conn, analyze(a), task)["window_s"] is None
        task.aligned = True
        task.notes = [(0.,1.,35), (1.,1.08,57), (2.,2.2,57), (2.25,5.,69)]
        result = grade(conn, analyze(a), task)
        assert result["window_s"] is None and result["measurements"]["usable_notes"] == 0
    with pytest.raises(ValueError, match="chưa đủ"):
        recheck_stems("melody", [2.,2.2], analyze(b), {"solo":stem}, 57)
    pair = audition(stem, [(0.,2.,57)], .25, .75)
    assert all(sf.info(BytesIO(data)).duration == .5 for data in pair)


def test_recheck_never_moves_to_loudest_region_of_b() -> None:
    _, _, mix, audio = example("vocal")
    stems = {k:analyze(data) for k,data in audio.items()}
    result = recheck_stems("vocal", [0.,.5], analyze(mix), stems)
    assert result["double_minus_lead_db"] == pytest.approx(-18.06, abs=.01)
    stems["double"].samples[:8000] = 0
    with pytest.raises(ValueError, match="chưa cùng đủ mức"):
        recheck_stems("vocal", [0.,.5], analyze(mix), stems)


def test_stem_grades_require_alignment_and_usable_audio(tmp_path: Path) -> None:
    with database(tmp_path/"test.db") as conn:
        index(conn)
        for skill in ("vocal", "voicing"):
            task, mix, _, stems = example(skill)
            report = analyze(mix)
            task.stems = {k:analyze(data) for k,data in stems.items()}
            task.aligned = False
            assert grade(conn, report, task)["window_s"] is None
            task.aligned = True
            stem = next(iter(task.stems.values()))
            stem.samples[:] = 0
            result = grade(conn, report, task)
            assert result["window_s"] is None and "Chưa đủ" in result["priority"]
            stem.samples = stem.samples[:-500]
            with pytest.raises(ValueError, match="thời lượng"):
                grade(conn, report, task)
        task.stems = {"keys": analyze(stems["keys"])}
        task.chord_start = 1.6
        assert grade(conn, report, task)["window_s"] is None
        task.chord_start = 2.1
        with pytest.raises(ValueError, match="Mốc hợp âm"):
            grade(conn, report, task)


def test_abstention_and_dataset(tmp_path: Path) -> None:
    with database(tmp_path/"test.db") as conn:
        index(conn)
        for skill in ("arrangement","pocket","lowend","vocal","voicing","selection","design"):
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



def test_arrangement_keeps_gap_out_of_levels_and_in_transition(tmp_path: Path) -> None:
    import numpy as np
    from coach.grading import section_contrast
    from coach.grading_examples import RATE, wav

    task, _, _, _ = example("arrangement")
    task.sections = (0., 2., 8., 14.)
    t = np.arange(14*RATE)/RATE
    samples = np.sin(2*np.pi*220*t)*np.where(t<2, .1, np.where(t<8, .8, .2))
    with database(tmp_path/"arrange.db") as conn:
        index(conn)
        take = grade(conn, analyze(wav(samples)), task)
        assert take["window_s"] == [8., 14.]
        assert take["measurements"]["transition_s"] == [4., 12.]
        assert section_contrast(take["measurements"]) == pytest.approx(6.02, abs=.01)
        samples[t<2] = 0
        quiet = grade(conn, analyze(wav(samples)), task)
        assert section_contrast(quiet["measurements"]) is None
