from contextlib import closing
from pathlib import Path
import sqlite3

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from api import memory13 as m
from api.main import create_app
from api.studies75 import assess
from tools.teaching12 import sample

OWNER="a"*64
SECOND="b"*64


def act(path: Path, action: str, book=None, owner=OWNER, **kw):
    return m.execute(path,m.Command13(owner=owner,action=action,token=book.token if book else "",**kw))


def test_independent_clock_and_replay(tmp_path: Path,monkeypatch) -> None:
    path=tmp_path/"old.db"
    path.write_bytes(b"untouched")
    now=1800000000000
    monkeypatch.setattr(m.time,"time",lambda:now/1000)
    assert not act(path,"read").plan and len(list(tmp_path.iterdir()))==1
    a=act(path,"start").book
    b=act(path,"start",owner=SECOND).book
    b=act(path,"choose",b,SECOND,skill="dynamics").book
    b=act(path,"suggest",b,SECOND)
    assert b.plan.skill=="dynamics"
    a=act(path,"suggest",a).book
    def submit(delta:int,independent=True,expressive=False):
        left=sample("hats",(delta,))
        report=assess("hats",left,b"")
        trial=m.measure("hats",left,b"",report.revision,independent,expressive)
        return m.execute(path,m.Command13(owner=OWNER,token=a.token,action="read"),trial)
    a=submit(0).book
    assert a.attempts[0].mode=="sample"
    a=submit(5,False).book
    a=submit(19,True,True).book
    first=submit(-22)
    assert first.plan.independent==1 and first.plan.due==[now+2*m.DAY,now+7*m.DAY]
    a=first.book
    assert submit(-22).book.token==a.token
    assert act(path,"read").plan.exercise!=b.plan.exercise
    now+=2*m.DAY-1
    assert len(act(path,"read").plan.due)==2
    now+=1
    second=submit(18)
    assert second.book.attempts[-1].review=="48h" and len(second.plan.due)==1
    assert "Tập riêng" in second.plan.exercise
    a=act(path,"skip",second.book).book
    assert not act(path,"read").plan
    now+=5*m.DAY
    third=submit(23)
    assert third.book.attempts[-1].review=="7d" and not third.plan.due
    a=act(path,"pause",third.book).book
    assert not act(path,"read").plan
    a=act(path,"stop",a).book
    with pytest.raises(HTTPException):
        submit(42)
    a=act(path,"forget",a,skill="hats").book
    assert a.attempts==[]
    assert act(path,"read",owner=SECOND).plan==b.plan
    assert path.read_bytes()==b"untouched"


def test_migration_conflict_and_restore(tmp_path: Path) -> None:
    path=tmp_path/"db"
    old=act(path,"start").book
    current=act(path,"choose",old,skill="voices").book
    with pytest.raises(HTTPException):
        act(path,"choose",old,skill="hook")
    db=path.with_name("db.practice13.sqlite3")
    with closing(sqlite3.connect(db)) as src,closing(sqlite3.connect(tmp_path/"copy.practice13.sqlite3")) as dest:
        src.backup(dest)
    assert act(tmp_path/"copy","read").book==current
    act(path,"erase",current)
    with pytest.raises(HTTPException):
        act(path,"start",current)
    assert not act(path,"read").book.preference
    with sqlite3.connect(db) as con:
        con.execute("PRAGMA user_version=99")
    with pytest.raises(HTTPException):
        act(path,"read")


@pytest.mark.parametrize("kind",["voices","hook","hats"])
def test_two_tabs_and_revision(tmp_path: Path,kind: str) -> None:
    app=create_app(tmp_path/"test.db")
    path="/api/v1/practice-memory"
    with TestClient(app,base_url="http://localhost",headers={"x-classroom":"1"}) as c:
        def change(action: str,token: str="",**kw):
            return c.post(path,json=dict(action=action,owner=OWNER,token=token,**kw))
        book=change("start").json()["book"]
        def save(token: str,offset: int,stale=False):
            a,b=sample(kind,(offset,)),sample(kind,(5,))
            rev=assess(kind,a,b).revision
            return c.post(f"{path}/{kind}?size={len(a)}&revision={0 if stale else rev}&independent=true",
                          headers={"x-owner":OWNER,"x-version":token},content=a+b)
        assert save(book["token"],1,True).status_code==409
        latest=save(book["token"],1).json()["book"]
        assert latest["attempts"][0]["mode"]=="guided"
        assert save(book["token"],1).status_code==409
        assert save(latest["token"],2).json()["book"]==latest
        backup={k:latest[k] for k in ["version","owner","preference","attempts"]}
        assert change("erase",latest["token"]).status_code==200
        assert save(latest["token"],1).status_code==409
        token=change("start").json()["book"]["token"]
        assert change("restore",token,backup=dict(backup,owner=SECOND)).status_code==422
        for _ in range(2):
            result=change("restore",token,backup=backup).json()["book"]
            token=result["token"]
            assert len(result["attempts"])==1 and result["attempts"][0]["mode"]=="imported"
        assert change("suggest",token).json()["plan"]["independent"]==0
        assert b"MThd" not in (tmp_path/"test.db.practice13.sqlite3").read_bytes()


def test_hats_drill_respects_the_measured_bar(tmp_path: Path) -> None:
    path=tmp_path/"book"
    current=act(path,"suggest",act(path,"start").book)
    for offset in (-15,20):
        raw=sample("hats",(offset,))
        trial=m.measure("hats",raw,b"",assess("hats",raw,b"").revision,True,False)
        cmd=m.Command13(owner=OWNER,token=current.book.token,action="read")
        current=m.execute(path,cmd,trial)
    plan=current.plan
    assert "ô 1" in plan.exercise and "hai nhát mỗi phách" in plan.exercise
    assert "bốn nhát" not in plan.exercise
    assert "240 tick" in plan.check and "ô 1" in plan.reason
    assert "b1-grid" not in plan.reason
    late=[r.model_copy(update={"finding":"b4-grid"}) for r in current.book.attempts]
    fourth=m.advice(current.book.model_copy(update={"attempts":late}),late[-1].at)
    assert "ô 4" in fourth.exercise and "bốn nhát" in fourth.exercise
    assert "120 tick" in fourth.check


def test_review_due_over_newer_skill_and_manual_override(tmp_path: Path,monkeypatch) -> None:
    now=1800000000000
    monkeypatch.setattr(m.time,"time",lambda:now/1000)
    path=tmp_path/"db"
    current=act(path,"suggest",act(path,"start").book)
    for kind in ("voices","hats"):
        raw=sample(kind,(1,))
        trial=m.measure(kind,raw,b"",assess(kind,raw,b"").revision,True,False)
        current=m.execute(path,m.Command13(owner=OWNER,token=current.book.token,action="read"),trial)
        now+=m.DAY
    assert current.plan.skill=="hats"
    due=act(path,"read")
    assert due.plan.skill=="voices" and "48 giờ" in due.plan.reason
    assert act(path,"choose",due.book,skill="dynamics").plan.skill=="dynamics"
