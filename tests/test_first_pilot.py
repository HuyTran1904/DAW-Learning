import json
from io import BytesIO
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from coach.first_pilot import FOLLOW_TEMPLATE, TEMPLATE, evaluate, summarize


BASE = TEMPLATE + (
    "private-A,mau,1,12,0,2,0,4,,,\n"
    "private-B,mau,0,5,1,1,0,0,,,private-note\n"
    "private-C,mau,1,20,0,0,0,0,1,2,\n"
    "private-D,mau,1,25,0,0,0,0,,,\n"
    "private-E,tu_xuat,1,10,0,0,0,0,,,\n"
).encode()


def test_followup_uses_only_observed_steps_and_preserves_missing() -> None:
    follow = FOLLOW_TEMPLATE+b" PRIVATE-a ,1,0,1,1\nprivate-b,0,,,\n"
    report = evaluate(BASE, follow)
    sample, own = report.branches
    assert sample["Dừng"] == 1 and sample["Chưa có kết quả 48h"] == 1
    assert sample["Quay lại"] == 2 and sample["Không quay lại"] == 1
    assert sample["Quay lại (%) trên số có kết quả"] == 66.7
    assert own["Quay lại (%) trên số có kết quả"] is None
    assert [row["Tự làm"] for row in report.follow_up] == [0, 1, 1, None, None, None]
    assert report.follow_up[0]["Có phiếu chi tiết"] == 1
    assert report.help_by_stage[1]["Phiên cần giúp"] == 2
    assert report.help_by_stage[1]["Tổng lượt giúp"] == 3
    assert report.help_by_stage[1]["Phiên cần giúp nhiều lần"] == 1
    exported = report.download()
    assert b"private" not in exported and json.loads(exported)["branches"] == report.branches
    assert summarize(BASE)[0]["Quay lại"] == 1


@pytest.mark.parametrize("lines", [
    b"unknown,1,0,0,0", b"private-a,0,,,\nPRIVATE-A,0,,,", b"private-a,1,1,0,",
    b"private-a,0,0,0,0", b"private-c,1,1,1,1", b"private-c,0,,,", b"private-a,1,2,0,0",
    b"private-a,1,1,1", b"private-a,,,,",
])
def test_followup_rejects_conflicts_without_exposing_session_codes(lines: bytes) -> None:
    with pytest.raises(ValueError, match="48 giờ dòng") as exc:
        evaluate(BASE, FOLLOW_TEMPLATE+lines)
    assert "private" not in str(exc.value)


def test_legacy_contact_count_can_be_confirmed_only_once() -> None:
    result = evaluate(BASE, FOLLOW_TEMPLATE+b"private-c,1,1,1,0")
    assert result.branches[0]["Quay lại"] == 1
    assert result.follow_up[2]["Chưa tự làm"] == 1
    assert evaluate(BASE, FOLLOW_TEMPLATE).branches == summarize(BASE)
    with pytest.raises(ValueError):
        evaluate(BASE, TEMPLATE)
    with pytest.raises(ValueError):
        evaluate(BASE, b"x"*1048577)


def test_panel_clears_previous_report_on_conflicting_input() -> None:
    app = AppTest.from_string("from coach.settings_ui import pilot_panel\npilot_panel()")
    with patch("streamlit.file_uploader", side_effect=[BytesIO(BASE), BytesIO(FOLLOW_TEMPLATE+b"private-A,1,1,1,0")]):
        app.run(timeout=10)
    assert not app.exception and len(app.dataframe) == 3 and len(app.get("download_button")) == 3
    with patch("streamlit.file_uploader", side_effect=[BytesIO(BASE), BytesIO(FOLLOW_TEMPLATE+b"private-C,0,,,")]):
        app.run(timeout=10)
    assert app.error and not app.dataframe and len(app.get("download_button")) == 2


def test_pilot_distinguishes_dropout_missing_followup_and_branches() -> None:
    assert summarize(TEMPLATE) == []
    rows = summarize(TEMPLATE + (
        'A,mau,1,20,0,0,1,2,1,3,\n'
        'B,mau,0,5,1,1,0,0,,,"mất tiếng, dừng"\n'
        'C,mau,1,30,0,0,2,0,0,,\n'
        'D,tu_xuat,0,15,0,0,1,0,,,export\n').encode())
    sample, own = rows
    assert sample["Hoàn thành (%)"] == 66.7
    assert sample["Trung vị phút hoàn thành"] == 25
    assert sample["Trợ giúp · san_pham"] == 3
    assert sample["Có kết quả liên hệ 48h"] == 2
    assert sample["Quay lại"] == sample["Tự làm đủ 3 bước"] == 1
    assert own["Bắt đầu"] == 1 and own["Trung vị phút hoàn thành"] is None


@pytest.mark.parametrize("bad", [
    "a,mau,1,5,0,0,0,0,,,", "B,mau,1,nan,0,0,0,0,,,",
    "B,mau,1,10,-1,0,0,0,,,", "B,mau,0,10,0,0,0,0,,,",
    "B,mau,1,10,0,0,0,0,0,3,", "B,mau,1,10,0,0,0,0,1,4,",
])
def test_invalid_records_cannot_silently_change_denominators(bad: str) -> None:
    with pytest.raises(ValueError, match="dòng 3"):
        summarize(TEMPLATE + b"A,mau,1,10,0,0,0,0,,,\n" + bad.encode())
