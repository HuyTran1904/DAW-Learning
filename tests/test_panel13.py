"""Worksheet software only. Scores here are synthetic controls in temporary storage."""
from pathlib import Path
import csv
import pytest
from tools import panel13 as panel
from tools.eval13 import cases,interval


def test_frozen() -> None:
    assert len(cases())==240 and interval(0,10)[1]<.3


def test_dispute(tmp_path: Path,monkeypatch) -> None:
    monkeypatch.setattr(panel,"evaluate",lambda *args:("control",False))
    folder=tmp_path/"control"
    panel.export(folder)
    with pytest.raises(ValueError):
        panel.grade(folder)
    for slot in [*panel.SLOTS,"adjudication"]:
        path=folder/(slot+".csv")
        with path.open(encoding="utf-8-sig",newline="") as f:
            rows=list(csv.reader(f))
        for i,row in enumerate(rows[1:]):
            row[4:]=["2"]*5+["0","synthetic control"]
            if i==0 and slot=="review-2":
                row[4]="0"
            if slot=="adjudication":
                row[9]="1"
        with path.open("w",encoding="utf-8-sig",newline="") as f:
            csv.writer(f).writerows(rows)
        if slot=="review-2":
            assert panel.grade(folder)["status"]=="BLOCKED"
    assert panel.grade(folder)["status"]=="FAIL"
