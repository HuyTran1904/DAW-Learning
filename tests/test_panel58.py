from pathlib import Path
import csv
from tools.bench58 import cases,PROBES
from coach.knowledge import catalog


def test_panel_pending_and_development_separation() -> None:
    tools=Path(__file__).resolve().parents[1]/"tools"
    rows=list(csv.DictReader((tools/"panel58.tsv").read_text("utf8").splitlines(),delimiter="\t"))
    old=list(csv.DictReader((tools/"open_fl57.tsv").read_text("utf8").splitlines(),delimiter="\t"))
    prior={i["question"] for i in old}|{s for row in cases() for s,_ in row}|{s for s,_ in PROBES}
    ids={r["id"] for r in catalog()}
    assert len({i["question"] for i in rows})==len(rows)==24
    assert all(i["question"] not in prior and i["id"] in ids for i in rows)
