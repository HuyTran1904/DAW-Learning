from collections import Counter
import csv
import json
from tools.teaching12 import CASES,export


def test_three_study_groups_and_blind_sheet(tmp_path):
    assert Counter(c.kind for c in CASES)=={"voices":8,"hats":8,"hook":8}
    assert len({c.prompt for c in CASES})==24
    assert export(tmp_path,tmp_path/"kb")==24
    audit=json.loads((tmp_path/"teaching.json").read_bytes())
    assert audit["status"]=="chưa thẩm định"
    with (tmp_path/"blind.csv").open(encoding="utf-8-sig") as source:
        rows=list(csv.reader(source))
    assert len(rows)==25
    for row in rows[1:]:
        assert row[3] and row[4] and not any(row[5:])
        assert "scoped" not in str(row) and "guided" not in str(row)
