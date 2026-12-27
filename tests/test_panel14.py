"""Only throwaway unit files, never grade production ballots."""
import csv
import json
import pytest
from tools.panel14 import export,grade


@pytest.mark.parametrize("fault",("blank","missing","duplicate","version","scale","leak","tamper","disagreement","none"))
def test_grade(tmp_path,fault):
    data=[[["voices","hats","hook"][i%3],str(i),"unit"] for i in range(36)]
    folder=tmp_path/"test"
    export(folder,data,data)
    for i in (1,2):
        f=folder/f"review-{i}.csv"
        with f.open(encoding="utf-8-sig",newline="") as source:
            rows=list(csv.reader(source))
        if fault!="blank":
            for r in rows[1:]:
                r[4:]=["2"]*5+["0","unit"]
        if i==2:
            if fault=="missing":
                rows.pop()
            if fault=="version":
                (folder/"status.json").write_text(json.dumps({"version":"old"}))
            if fault=="duplicate":
                rows.append(rows[1])
            if fault=="scale":
                rows[1][5]="3"
            if fault=="leak":
                (folder/"private.json").write_text("{}")
            if fault=="tamper":
                rows[1][2]="changed"
            if fault=="disagreement":
                rows[1][4]="0"
        with f.open("w",encoding="utf-8-sig",newline="") as out:
            csv.writer(out).writerows(rows)
    if fault=="none":
        assert grade(folder)["results"]["14"]["mean"]==10
    elif fault=="disagreement":
        assert grade(folder)["status"]=="BLOCKED"
    else:
        with pytest.raises(ValueError):
            grade(folder)
