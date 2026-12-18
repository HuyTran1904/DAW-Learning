from io import BytesIO
import csv
import json
from pathlib import Path
from shutil import copyfile
import sqlite3
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from coach.grading_library import CATALOG, ensure_index, fingerprint
from coach.retrieval_eval import Result, blank_template, evaluate, source_catalog, summary

HEADER = b"question,source_id,section\n"
FIXTURE = HEADER + b"Fruity Balance,fl-balance,Parameters\nFruity Balance,fl-mixer,Mixer Controls\nxyzzy,,\n"


def test_retrieval_evaluation_with_alternatives() -> None:
    with sqlite3.connect(":memory:") as conn:
        ensure_index(conn)
        known, outside = evaluate(conn, FIXTURE)
        assert known.rank == 1 and len(known.expected) == 2
        assert not outside.expected and not outside.returned
        for invalid in [HEADER, b"bad", HEADER+b"q,fl-balance,nope", FIXTURE+b"xyzzy,fl-balance,Parameters",
                        HEADER+b'"unfinished', HEADER+b"\xff,,", HEADER+b",,"]:
            with pytest.raises(ValueError):
                evaluate(conn, invalid)


def test_reviewer_opens_evaluation(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Duyệt nhận xét").run()
    def upload(label: str, **kwargs):
        return BytesIO(FIXTURE) if "CSV UTF-8" in label else []
    with patch("streamlit.file_uploader", side_effect=upload):
        next(r for r in app.radio if r.label == "Nguồn bài").set_value("Đánh giá truy xuất nguồn").run()
    assert not app.exception and not app.error
    assert [m.value for m in app.metric] == ["1/1", "1/1", "1/1"]
    assert len(app.dataframe[0].value) == 2
    with patch("streamlit.file_uploader", side_effect=upload):
        next(c for c in app.checkbox if c.label=="Chỉ xem câu cần kiểm tra lại").check().run()
        assert not app.dataframe and app.info


def test_local_queries_and_index_upgrade() -> None:
    with sqlite3.connect(":memory:") as conn:
        ensure_index(conn)
        conn.execute("DELETE FROM grade_terms")
        conn.execute("UPDATE grade_index_version SET digest='fts5-v2-old'")
        ensure_index(conn)
        data = Path(__file__).with_name("retrieval_queries.csv").read_bytes()
        report = summary(evaluate(conn, data))
        assert report["index"] == fingerprint(CATALOG)
        assert report["known"] == report["top1"] == report["top3"] == 24
        assert report["outside"] == report["correctly_empty"] == 4
        assert not report["missed"] and not report["unexpected_results"]
        assert blank_template().decode("utf-8-sig").splitlines() == ["question,source_id,section"]
        catalog = source_catalog(conn).decode("utf-8-sig").splitlines()
        assert catalog[0] == "source_id,section"
        assert list(csv.reader(catalog[1:])) == [list(row) for row in conn.execute(
            "SELECT id,section FROM grade_sources ORDER BY id,section")]


def test_summary_distinguishes_lower_rank_missing_and_unexpected() -> None:
    hit = ("private source","private section")
    results = [Result("private question", (hit,), (("other","title"),hit)),
               Result("unknown", (hit,), ()), Result("outside", (), (hit,))]
    report = summary(results)
    assert report["known"] == 2 and report["top1"] == 0 and report["top3"] == 1
    assert report["missed"] == report["unexpected_results"] == 1
    assert "private" not in json.dumps(report)
