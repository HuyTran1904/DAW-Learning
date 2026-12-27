"""Private scheduling, isolation and transfer, controlled UTC clock."""
import sqlite3
from pathlib import Path
import pytest
from api import memory13 as m


def entry(day:int, i:int, review:str="new") -> m.Attempt:
    return m.Attempt(kind="hats", at=day*m.DAY, revision=f"{i:020x}",fingerprint=f"{i:032x}",
                     mode="independent",finding="b1-grid",value=0,unit="tick",
                     review=review,confidence="measured",code="match")


def test_late_is_not_two_reviews(tmp_path,monkeypatch):
    now=0
    monkeypatch.setattr(m.time,"time",lambda:now/1000)
    cmd=m.Command13(owner="1"*64,action="start")
    def do(name:str,e=None):
        cmd.action=name
        v=m.execute(tmp_path/"x",cmd,e)
        cmd.token=v.book.token
        return v.plan
    do("start")
    do("suggest")
    do("read",entry(0,1))
    now=7*m.DAY-1
    assert not do("read").missed
    now+=1
    assert do("read").missed==[2*m.DAY]
    assert do("read").due==[now]
    now+=1
    late=do("read",entry(7,2))
    assert late.missed==[2*m.DAY] and not late.due and not late.transfer
    assert do("pause") is None


def test_transfer():
    book=m.PracticeBook13(owner="0"*64,saving=True,personalize=True,
                           attempts=[entry(0,1),entry(1,2),entry(2,3,"48h")])
    assert m.advice(book,2*m.DAY).transfer
    book.attempts[-1].mode="imported"
    assert not m.advice(book,2*m.DAY).transfer
    book.attempts[-1]=entry(2,2,"48h")
    assert not m.advice(book,2*m.DAY).transfer


def test_migrate_rollback(tmp_path:Path):
    path=tmp_path/"old"
    db=tmp_path/"old.practice13.sqlite3"
    old=m.PracticeBook13(owner="5"*64,saving=True,attempts=[entry(1,1)])
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE notebooks(owner TEXT PRIMARY KEY, data TEXT NOT NULL)")
        conn.execute("INSERT INTO notebooks VALUES(?,?)",(old.owner,old.model_dump_json()))
        conn.execute("PRAGMA user_version=1")
    cmd=m.Command13(owner=old.owner,action="read")
    assert m.execute(path,cmd).book.attempts==old.attempts
    cmd.action="suggest"
    new=m.execute(path,cmd)
    assert new.book.attempts==old.attempts
    with sqlite3.connect(db) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0]==2
    cmd.action="read"
    assert m.execute(path,cmd)==new
    assert m.execute(tmp_path/"old.before14",cmd).book==old


def test_drill_evidence():
    from io import BytesIO
    import numpy as np
    import soundfile as sf
    import mido

    def example(velocity=84):
        out=BytesIO()
        f=mido.MidiFile(type=1)
        for ch,num,count in [(0,60,17),(9,42,8),(9,36,2),(1,41,2)]:
            track=f.add_track()
            for i in range(count):
                track.append(mido.Message("note_on",channel=ch,note=num,velocity=velocity if i%2==0 else 52))
                track.append(mido.Message("note_off",channel=ch,note=num,time=240 if i<8 else 200))
        f.save(file=out)
        return out.getvalue()

    for kind in ("kickbass","structure","dynamics","timing"):
        a=m.drill(kind,example(),True)
        b=m.drill(kind,example(90),False)
        assert a.code=="match" and b.mode=="guided"
        assert (a.fingerprint!=b.fingerprint)==(kind=="dynamics")
    x=np.sin(np.arange(48000)/10)*.25
    for phase in (1,-1):
        out=BytesIO()
        sf.write(out,np.column_stack((x,x*phase)),48000,format="WAV",subtype="FLOAT")
        a=m.drill("balance",out.getvalue(),True)
        assert a.value==(100 if phase==1 else 0)


def test_interrupted_migration_and_erase(tmp_path):
    from fastapi import HTTPException
    owner="2"*64
    path=tmp_path/"trial"
    cmd=m.Command13(owner=owner,action="start")
    old=m.execute(path,cmd).book
    db=tmp_path/"trial.practice13.sqlite3"
    with sqlite3.connect(db) as conn:
        conn.execute("PRAGMA user_version=1")
    cmd.token=old.token
    cmd.action="restore"
    with pytest.raises(HTTPException):
        m.execute(path,cmd)
    with sqlite3.connect(db) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0]==1
    cmd.action="suggest"
    cmd.token=m.execute(path,cmd).book.token
    cmd.action="erase"
    m.execute(path,cmd)
    cmd.action="read"
    assert not m.execute(tmp_path/"trial.before14",cmd).book.token
