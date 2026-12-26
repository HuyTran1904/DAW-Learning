import errno
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import pytest

from tools.store59 import check_ready,connect,current,ingest,logical,manifest,publish,records,revoke,stream
from tools.warehouse59 import backup,validate
from tools.groups59 import clean,plan


def row(n: int) -> dict:
    return dict(id=f"record-{n}",previous=None,payload={"text":f"F♯m {n}"})


def test_parts_retry_and_changed_proposal(tmp_path: Path) -> None:
    root=tmp_path/"shards"
    m=publish(root,"candidates",(row(i) for i in range(4050)))
    assert [p["lines"] for p in m["parts"]]==[2000,2000,50]
    db=tmp_path/"edit.db"
    with closing(connect(db)) as c:
        with pytest.raises(InterruptedError):
            ingest(c,root,1)
        with pytest.raises(ValueError):
            check_ready(c)
    with closing(connect(db)) as c:
        assert ingest(c,root)["writes"]==2050
        sig=logical(c)
        for _ in range(2):
            assert ingest(c,root)["writes"]==0 and logical(c)==sig
        assert backup(c,tmp_path/"old.db")==validate(c)
        uid,rev,_=next(current(c,"candidates"))
        new=tmp_path/"revised"
        publish(new,"candidates",[dict(id=uid,previous=rev,payload={"text":"B♭m"})])
        assert ingest(c,new)["writes"]==1 and logical(c)!=sig
        assert ingest(c,root)["writes"]==0
        assert next(current(c,"candidates"))[2]["text"]=="B♭m"
        revoke(c,uid)
        generation=check_ready(c)
        revoke(c,uid)
        assert generation==check_ready(c)
        with closing(connect(tmp_path/"old.db")) as old:
            assert logical(old)==sig
        c.execute("UPDATE history SET body=x'00'")
        with pytest.raises(ValueError):
            validate(c)


def test_protect_parts_and_names(tmp_path: Path) -> None:
    root=tmp_path/"shards"
    publish(root,"rights",[row(1)])
    p=root/"00000.jsonl"
    assert list(records(root,"rights"))==[row(1)]
    with pytest.raises(ValueError):
        list(records(root,"decisions"))
    extra=root/"other"
    extra.write_bytes(b"")
    with pytest.raises(ValueError):
        manifest(root)
    extra.unlink()
    data=p.read_bytes()
    for raw in (data+b"x",data[:-1],b"z"+data[1:]):
        p.write_bytes(raw)
        with pytest.raises(ValueError):
            list(records(root,"rights"))
    p.unlink()
    with pytest.raises(ValueError):
        manifest(root)
    for raw in (b"\xff\n",b'{"x":1,"x":1}\n',b"{}\n{" , b"x"*150000+b"\n"):
        source=tmp_path/"bad"
        source.write_bytes(raw)
        with pytest.raises(ValueError):
            list(stream(source))


def test_disk_full_and_scope(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(_: int) -> None:
        raise OSError(errno.ENOSPC,"test only")
    dest=tmp_path/"sample"
    with monkeypatch.context() as m:
        m.setattr("tools.store59.os.fsync",fail)
        with pytest.raises(OSError):
            publish(dest,"load",[row(0)])
    assert not dest.exists()
    publish(dest,"load",[row(0)])
    with closing(connect(tmp_path/"local.db")) as db:
        with pytest.raises(PermissionError):
            ingest(db,dest)
        assert check_ready(db)==0
        db.execute("BEGIN IMMEDIATE")
        with pytest.raises(sqlite3.OperationalError),closing(sqlite3.connect(tmp_path/"local.db",timeout=.01)) as other:
            other.execute("BEGIN IMMEDIATE")


def test_global_groups_never_split_related_work() -> None:
    assert clean("F♯m")!=clean("Fm")
    def case(i: int) -> dict:
        return dict(lesson=str(i),task="teaching",author=f"author-{i}",project=f"music-{i}",
            family=f"idea-{i}",provenance=f"source-{i}",references=[],request=f"kick C major {i}",proposed_answer=f"try {i}")
    rows=[case(i) for i in range(16)]
    rows[1]["references"].append(rows[0]["provenance"])
    rows[2]["author"]=rows[1]["author"]
    rows[3]["family"]=rows[2]["family"]
    rows[4]["request"]="Thử dịch câu hát vào phách một tại 96 BPM cho C"
    rows[5]["request"]="Thử dịch câu hát vào phách một tại 80 BPM cho D"
    rows[6]["proposed_answer"]=rows[7]["proposed_answer"]
    rows[8]["media"]=rows[9]["media"]=["same-audio"]
    report,assignment=plan(rows)
    assert len(set(assignment.values()))==3 and report["largest"]==4
    assert assignment["0"]==assignment["3"]
    for i in (4,6,8):
        assert assignment[str(i)]==assignment[str(i+1)]
    assert plan(rows[::-1])[1]==assignment
    assert not plan([dict(r,author="single") for r in rows])[1]
    assert not plan([*rows,dict(case(17),task="intent")])[1]
