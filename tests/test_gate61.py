from contextlib import closing
from datetime import date,timedelta
from hashlib import sha256
from pathlib import Path

import pytest
from tools.store59 import connect,publish,ingest,revoke
from tools.editor60 import rows
from tools.review61 import validate,page
from tools.freeze61 import assess,freeze


def test_quarantine_has_no_implicit_grants(tmp_path: Path) -> None:
    items=list(rows())
    path=tmp_path/"items"
    publish(path,"candidates",items)
    with closing(connect(tmp_path/"private.sqlite3")) as db:
        ingest(db,path)
        assert page(db,tmp_path/"review.html")==46
        report=freeze(db,tmp_path,tmp_path/"out")
        assert not report["approved"] and report["issues"]["rights"]==46 and not (tmp_path/"out").exists()
        row=items[0]["payload"]
        ballot=dict(version="6.1",item=row["key"],digest=row["digest"],role="teacher",
                    reviewer="unit-1",day=date.today().isoformat(),verdict="accept",reason="test only",serious=False)
        for changes in (dict(serious=True),dict(reviewer="Codex"),dict(day="2099-01-01"),dict(digest="0"*64)):
            with pytest.raises(ValueError):
                validate(db,dict(ballot,**changes))
        proof=b"test-only evidence"
        checksum=sha256(proof).hexdigest()
        (tmp_path/checksum).write_bytes(proof)
        record=dict(provenance=row["source"],training=True,consent=False,withdrawn=False,original=True,reviewer="unit-2",
                    digest=row["digest"],proof=checksum,expires=(date.today()+timedelta(days=3)).isoformat(),
                    display=False,retrieval=False,transfer=False,release=False)
        for kind,entries in (("rights",[record]),("decisions",[ballot,dict(ballot,role="owner",reviewer="unit-2")])):
            p=tmp_path/kind
            publish(p,kind,[dict(id=str(i),previous=None,payload=v) for i,v in enumerate(entries)])
            ingest(db,p)
        report,_=assess(db,tmp_path)
        assert report["approved"]==1 and report["status"]=="BLOCKED"
        (tmp_path/checksum).write_bytes(b"wrong proof")
        assert assess(db,tmp_path)[0]["approved"]==0
        (tmp_path/checksum).write_bytes(proof)
        revoke(db,row["source"])
        assert assess(db,tmp_path)[0]["issues"]["withdrawn"]==1

def test_rejected_or_stale_decision_not_reused(tmp_path: Path) -> None:
    item=next(rows())
    with closing(connect(tmp_path/"editor.db")) as db:
        publish(tmp_path/"in","candidates",[item])
        ingest(db,tmp_path/"in")
        vote=dict(version="6.1",item=item["id"],digest=item["payload"]["digest"],role="owner",reviewer="unit-2",
                  day=date.today().isoformat(),verdict="revise",reason="sample only",serious=False)
        validate(db,vote)
        for change in ({"role":"author"},{"reason":"name@host.com"},{"reviewer":"AI"},{"verdict":"ok"}):
            with pytest.raises(ValueError):
                validate(db,dict(vote,**change))
