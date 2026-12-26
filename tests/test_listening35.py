import csv
import json
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from tools.listening35 import make


def test_pack_is_blinded_diverse_and_contains_no_review_results(tmp_path:Path) -> None:
    folder=tmp_path/"pack"
    make(folder,tmp_path/"index")
    key=json.loads((folder/"organizer-only.json").read_text("utf8"))
    assert len(key)==12
    for genre in ["R&B","Trap","Pop"]:
        items=[x for x in key.values() if x["genre"]==genre]
        assert {x["scope"] for x in items}=={"mono","peak","bass","level"}
        assert sorted(x["modified"] for x in items)==["A","A","B","B"]
    for scope in ("mono","peak","level","bass"):
        assert {x["modified"] for x in key.values() if x["scope"]==scope}=={"A","B"}
    for name,trial in key.items():
        assert trial["reference"]["A"]!=trial["reference"]["B"]
        assert trial["levels"] in (["new","deep"],["deep","new"])
        directory=folder/"listen"/name
        for n in ("A.wav","B.wav","hint-1.txt","hint-2.txt"):
            assert (directory/n).stat().st_size>0
        assert "modified" not in (directory/"hint-1.txt").read_text("utf8")
    for who in (1,2):
        with (folder/"listen"/f"listener-{who}.csv").open(encoding="utf-8-sig") as f:
            records=list(csv.reader(f))[1:]
        assert len(records)==24 and all(not any(row[2:]) for row in records)
    with pytest.raises(FileExistsError):
        make(folder,tmp_path/"index")
