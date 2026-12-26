import pytest
from tools.readiness80 import accept_evidence,lock
from pathlib import Path
from datetime import date
from hashlib import sha256
from tools.store59 import data


@pytest.mark.parametrize("field",["identity","model","expiry","step","count","payload","ok"])
def test_no_manual_flags(tmp_path:Path,field:str)->None:
    payload=data({"reviewed":5,"verified":5,"failed":0})
    (tmp_path/"evidence.json").write_bytes(payload)
    expected={"revision":"a"*40,"catalog":"b"*64,"policy":"v8","logical":"c"*64,"model":"d"*64}
    item=dict(identity=expected.copy(),expires="2030-01-01",exit=0,artifact="evidence.json",
              sha256=sha256(payload).hexdigest(),steps=[{"exit":0}])
    if field=="identity":item["identity"]["revision"]="x"*40
    if field=="model":item["identity"]["model"]="0"*64
    if field=="expiry":item["expires"]="2026-12-24"
    if field=="step":item["steps"][0]["exit"]=2
    if field=="payload":item["sha256"]="a"*64
    def check()->None:
        accept_evidence(tmp_path,item,expected,6 if field=="count" else 5,date(2026,12,24))
    if field=="ok":
        check()
    else:
        with pytest.raises(ValueError):
            check()


def test_single_use_across_revision_and_labels(tmp_path:Path)->None:
    info={"retrieval":"a"*64,"revision":"b"*40}
    lock(tmp_path,info,"held")
    lock(tmp_path,info,"heldFL")
    with pytest.raises(FileExistsError):
        lock(tmp_path,dict(info,revision="c"*40),"held")
    with pytest.raises(ValueError):
        lock(tmp_path,info,"held2")
