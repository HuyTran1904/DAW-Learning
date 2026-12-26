from datetime import date
from pathlib import Path
import pytest
from tools.snapshot78 import validate_rows
from tools.store59 import publish


def check(tmp:Path,change:str)->None:
    assignments={"one":"train","two":"dev","three":"test"}
    parts={}
    for name,key in (("train","one"),("dev","two")):
        rows=[dict(id=key,digest="a"*64,payload={})]
        if change=="leak" and name=="dev":
            rows[0]["id"]="three"
        parts[name]=publish(tmp/name,name,rows)["digest"]
    report=dict(parts=parts,split={"train":1,"dev":1,"test":1},permission_expiry="2030-01-01",schema="7.8")
    if change=="count":report["split"]["train"]=50000
    if change=="missing":del assignments["three"]
    if change=="expired":report["permission_expiry"]="2026-12-24"
    if change=="policy":report["schema"]="6.1"
    if change=="hash":parts["dev"]="a"*64
    validate_rows(tmp,report,assignments,date(2026,12,24))


@pytest.mark.parametrize("change",["count","missing","expired","policy","leak","hash"])
def test_snapshot_gate(tmp_path:Path,change:str)->None:
    with pytest.raises(ValueError):
        check(tmp_path,change)


def test_isolated_fixture_only(tmp_path:Path)->None:
    check(tmp_path,"ok")
