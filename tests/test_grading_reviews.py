from copy import deepcopy
import json
from pathlib import Path
from shutil import copyfile
from io import BytesIO
import sqlite3
import subprocess
import sys
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from coach.grade_cases import save_case, stored, training_rows
from coach.grading_examples import example, examples
from coach.grading_reviews import (
    CRITERIA, DECISIONS, LABELS, RATINGS, bundle, history, import_bundle,
    FL_RESULTS, aggregate_report, import_bundles, pilot_report, revoke_training, submit, summary,
)
from coach.history import database
from coach.settings_ui import erase_library

NOTE = dict(label=LABELS[0],window_s=[.5,1.5],evidence="Hai đoạn khác mức",
            limitation="Cần nghe cùng lời",check="Loop lại ở mức nghe tương đương.")
AUDIT = dict(decision=DECISIONS[0],reason="Có đoạn đối chiếu",alternative="",
             ratings={k:RATINGS[0] for k in CRITERIA})


def test_trial_coverage_and_timing(tmp_path: Path) -> None:
    with database(tmp_path/"pilot.db") as conn:
        case = examples(conn)[0]
        assert case["grade"]["window_s"] == [1., 2.]
        for i, span in enumerate((None, [0.,1.], [1.,2.], None)):
            note = dict(NOTE, window_s=span)
            submit(conn, case, str(i), note, None, 0)
            audit = dict(AUDIT)
            if i:
                audit["fl_trial"] = {"result": FL_RESULTS[i], "observation": "Nội dung riêng"}
            submit(conn, case, str(i), note, audit, 1)
        totals, details = pilot_report(conn, [case])
        row, = totals
        assert row["Phiếu"] == 4 and row["Phiếu đủ hai mốc"] == 2
        assert row["Trung vị giao / hợp"] == .5
        assert row["Tự làm / đã thử"] == "1/3" and row["Cần trợ giúp"] == row["Chưa làm được"] == 1
        assert sum(d["Quan sát"] == "Nội dung riêng" for d in details) == 3
        assert "Nội dung riêng" not in json.dumps(aggregate_report(totals, True), ensure_ascii=False)
        for invalid in (None, {}, dict(result=FL_RESULTS[0], observation="abc"),
                        dict(result=FL_RESULTS[1], observation=" ")):
            with pytest.raises(ValueError, match="FL Studio"):
                submit(conn, case, "0", dict(NOTE, window_s=None), dict(AUDIT, fl_trial=invalid), 2)
        submit(conn, case, "3", note, dict(AUDIT, fl_trial=dict(result=FL_RESULTS[1], observation="Đã thử lại")), 2)
        payload = bundle(case, history(conn,case)).encode()
    with database(tmp_path/"copy.db") as conn:
        import_bundle(conn, payload)
        totals, _ = pilot_report(conn, stored(conn))
        assert totals[0]["Tự làm / đã thử"] == "2/3"
        assert totals[0]["Chưa làm được"] == 0


def test_independent_notes_and_roundtrip(tmp_path: Path) -> None:
    path = tmp_path/"old.sqlite3"
    with database(path) as conn:
        case = examples(conn)[0]
        save_case(conn,case)
        submit(conn,case,"A",NOTE,None,0)
        submit(conn,case," a ",NOTE,None,0)
        submit(conn,case,"a",NOTE,AUDIT,1)
        submit(conn,case,"b",NOTE,None,0)
        submit(conn,case,"b",NOTE,AUDIT,1)
        assert summary(history(conn,case))["agreement"] == "Cùng nhãn và kết luận"
        changed = dict(AUDIT,decision=DECISIONS[1],alternative="Giữ chorus tối giản")
        submit(conn,case,"b",NOTE,changed,2)
        records = history(conn,case)
        assert summary(records)["agreement"] == "Có bất đồng"
        assert summary(records)["completed"] == 2
        totals, details = pilot_report(conn,stored(conn))
        assert totals[0]["Phiếu"] == 2 and totals[0]["Ca bất đồng"] == 1
        assert totals[0]["Bắt lỗi oan trên bài đã ổn"] == "0/2"
        assert details[0]["Giao / hợp"] == pytest.approx(.333)
        assert totals[0]["Tự làm / đã thử"] == "—"
        with pytest.raises(ValueError):
            submit(conn,case,"b",NOTE,AUDIT,2)
        with pytest.raises(ValueError):
            submit(conn,case,"b",dict(NOTE,evidence="Sửa sau khi thấy đáp án"),AUDIT,3)
        assert stored(conn) == [case] and case["review"] == "draft"
        payload = bundle(case,records).encode()
    with database(tmp_path/"new.sqlite3") as conn:
        import_bundle(conn,payload)
        import_bundle(conn,payload)
        assert stored(conn) == [case]
        assert history(conn,case) == records
        assert bundle(case,history(conn,case)).encode() == payload
        conflict = deepcopy(records)
        conflict["a"][1]["audit"]["reason"] = "Có sửa"
        with pytest.raises(ValueError):
            import_bundle(conn,bundle(case,conflict).encode())
        assert history(conn,case) == records
    erase_library(path)
    with database(path) as conn:
        assert not history(conn,case) and not stored(conn)


def test_atomic_rejection_and_training_withdrawal(tmp_path: Path) -> None:
    with database(tmp_path/"db") as conn:
        case = examples(conn)[0]
        for window in ([1.,1.],[0.,3.],[-.1,.1],[float("nan"),1.]):
            with pytest.raises(ValueError):
                submit(conn,case,"x",dict(NOTE,window_s=window),None,0)
        assert not stored(conn)
        row = {"saved":"2026-12-16T12:00:00+00:00","note":NOTE,"audit":None}
        with pytest.raises(ValueError):
            import_bundle(conn,bundle(case,{"a":[row],"b":[None]}).encode())
        assert not stored(conn)
        permitted = dict(case,rights="training-authorized",rights_basis="Test fixture",
                         review="approved",reviewers=["test"])
        save_case(conn,permitted)
        assert len(list(training_rows(stored(conn),"test"))) == 1
        revoke_training(conn,permitted)
        with pytest.raises(ValueError):
            import_bundle(conn,bundle(permitted,{"x":[row]}).encode())
        assert not list(training_rows(stored(conn),"test"))


def test_merge_pilot_bundles_and_export_coverage(tmp_path: Path) -> None:
    path = tmp_path / "pilot thư viện.sqlite3"
    with database(path) as conn:
        fixtures = examples(conn)
        pop = fixtures[0]
        pop = dict(pop, provenance="self-produced")
        second_take = dict(pop, take="repeat-take")
        blind = {"saved": "2026-12-16T01:00:00+00:00", "note": NOTE, "audit": None}
        audit = {**blind, "saved": "2026-12-16T01:01:00+00:00", "audit": AUDIT}
        alternative = {**AUDIT, "decision": DECISIONS[1], "alternative": "Giữ bản A"}
        first = bundle(pop, {"a": [blind, audit]}).encode()
        second = bundle(pop, {"b": [blind, dict(audit, audit=alternative)]}).encode()
        other = bundle(second_take, {"a": [blind]}).encode()
        conflict = bundle(pop, {"a": [blind, dict(audit, audit=alternative)]}).encode()
        import_bundles(conn, (first,))
        with pytest.raises(ValueError, match="Gói thứ 3"):
            import_bundles(conn, (second, other, conflict))
        assert stored(conn) == [pop]
        assert list(history(conn, pop)) == ["a"]
        assert import_bundles(conn, (first, second, other, second)) == 4
        assert len(stored(conn)) == 2
        assert len(history(conn, pop)["b"]) == 2
        trap = next(case for case in fixtures if case["skill"] == "lowend" and case["take"] == "context")
        import_bundle(conn, bundle(trap, {"a": [blind, audit], "b": [blind, audit]}).encode())

    snapshot = path.read_bytes()
    result = subprocess.run(
        [sys.executable, "-m", "coach.grading_reviews", "--db", str(path), "report"],
        check=True, capture_output=True,
    )
    report = json.loads(result.stdout)
    row, = report["groups"]
    assert row["Ca"] == 2 and row["Bài gốc"] == 1
    assert row["Ca đã đối chiếu"] == 1 and row["Ca có ít nhất hai phiếu"] == 1
    assert row["Bài gốc có ca hai phiếu"] == 1 and row["Ca bất đồng"] == 1
    assert path.read_bytes() == snapshot
    assert "Giữ bản A" not in json.dumps(report, ensure_ascii=False)


def test_review_screen_hides_grade_until_saved(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py",entry)
    app = AppTest.from_file(str(entry),default_timeout=25).run()
    app.radio(key="page").set_value("Duyệt nhận xét").run()
    app.text_input[0].set_value("Thu").run()
    assert not app.exception and not app.error
    assert not any("Đối chiếu với gia sư" in s.value for s in app.subheader)
    assert not any(c.value.startswith("Độ tin cậy") for c in app.caption)
    for widget,value in zip(app.text_area,[NOTE["evidence"],NOTE["limitation"],NOTE["check"]]):
        widget.set_value(value)
    app.selectbox[-1].set_value(LABELS[0])
    next(b for b in app.button if b.label=="Lưu phiếu nghe").click().run()
    assert any("Đối chiếu với gia sư" in s.value for s in app.subheader)
    assert any(c.value.startswith("Độ tin cậy") for c in app.caption)
    app.selectbox[-1].set_value(DECISIONS[0])
    app.text_area[0].set_value("Đúng mục tiêu")
    next(r for r in app.radio if r.label=="Kết quả người học thực hiện").set_value(FL_RESULTS[2])
    next(t for t in app.text_area if t.label=="Điều quan sát được trong FL Studio").set_value("Cần chỉ vị trí Mixer")
    next(b for b in app.button if b.label=="Lưu đối chiếu").click().run()
    assert not app.exception and not app.error
    assert app.get("download_button")
    app.text_input[0].set_value("Nam").run()
    assert not any("Đối chiếu với gia sư" in s.value for s in app.subheader)
    assert all(not w.value for w in app.text_area)
    next(r for r in app.radio if r.label=="Nguồn bài").set_value("Báo cáo pilot").run()
    assert not app.dataframe
    app.checkbox[0].check().run()
    assert len(app.dataframe) == 2 and not app.exception
    assert app.dataframe[0].value.iloc[0]["Tự làm / đã thử"] == "0/1"
    assert app.dataframe[1].value.iloc[0]["Quan sát"] == "Cần chỉ vị trí Mixer"
    with database(tmp_path/"practice.sqlite3") as conn:
        case, = stored(conn)
        assert summary(history(conn,case))["completed"] == 1


def test_reopen_restored_pair_with_missing_or_wrong_audio(tmp_path: Path) -> None:
    entry = tmp_path/"app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py",entry)
    original = tmp_path/"old.db"
    with database(original) as conn:
        case = examples(conn)[0]
        case.update(provenance="self-produced",reflection="Nghe chưa rõ khi giảm mức.")
        case["revision"].update(choice="Chưa nghe rõ khác biệt",loop_s=[1.,2.])
        save_case(conn,case)
        submit(conn,case,"a",NOTE,None,0)
        target = sqlite3.connect(tmp_path/"practice.sqlite3")
        try:
            conn.backup(target)
        finally:
            target.close()
    with database(tmp_path/"practice.sqlite3") as restored:
        assert history(restored,case)["a"][0]["note"] == NOTE
    _,a,b,_ = example("arrangement")
    app = AppTest.from_file(str(entry),default_timeout=30).run()
    app.radio(key="page").set_value("Lịch sử dự án").run()
    assert any(case["reflection"] == element.value for element in app.text)
    assert any("Nghe lại đúng đoạn" in element.value for element in app.text)
    with patch("streamlit.file_uploader",side_effect=[BytesIO(b),BytesIO(a)]):
        app.run()
        assert len(app.warning) == 2 and not app.get("iframe")
    with patch("streamlit.file_uploader",side_effect=[BytesIO(a),BytesIO(b)]):
        app.run()
        assert app.get("iframe") and not app.exception


def test_independent_abstentions_distinct_from_unreviewed(tmp_path: Path) -> None:
    with database(tmp_path/"pilot.db") as conn:
        case = next(row for row in examples(conn) if row["grade"]["confidence"].startswith("Chưa đủ"))
        assert pilot_report(conn, [case])[0][0]["Từ chối đúng / phiếu thiếu dữ liệu"] == "—"
        note = dict(NOTE, label=LABELS[3], window_s=None)
        submit(conn, case, "p1", note, None, 0)
        submit(conn, case, "p1", note, AUDIT, 1)
        totals, _ = pilot_report(conn, [case])
        assert totals[0]["Từ chối đúng / phiếu thiếu dữ liệu"] == "1/1"
