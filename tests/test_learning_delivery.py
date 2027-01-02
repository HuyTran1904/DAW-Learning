from pathlib import Path
from tests.test_foundation_journal import BOOK,write
from api.foundation_journal import journal
from api.foundation_drills import task


def test_two_distinct_time_errors_not_device_or_duplicate(tmp_path:Path)->None:
    path=tmp_path/"session.db"
    def wrong(seed:int):
        w=write(seed)
        w.answer.values[0]=1
        return w
    a=wrong(1)
    for w in (a,a,wrong(21)):
        assert not journal(path,w,1)[1].recurring
    muted=wrong(2)
    muted.answer.listening="device"
    assert not journal(path,muted,2)[1].recurring
    plan=journal(path,wrong(3),4)[1]
    assert plan.recurring=="duration" and plan.challenge>=2000
    assert task(write(plan.challenge).answer).sounds[0].bpm!=74
    assert not journal(path,BOOK.model_copy(update={"profile":"other"}))[1].recurring
    assert not plan.due


def test_clock_in_other_book_and_challenge(tmp_path:Path)->None:
    path=tmp_path/"due.db"
    journal(path,write(1),1)
    end=journal(path,write(2),2)[1].due
    second=BOOK.model_copy(update={"project":"second"})
    assert not journal(path,second,end-1)[1].ready
    assert journal(path,second,end+100)[1].ready
    w=write(3)
    w.mode="exam"
    assert journal(path,w,end+100)[1].due==end+100+7*86400


def test_import_validates_all_pages_and_rolls_back(tmp_path:Path)->None:
    import json
    from contextlib import closing
    import sqlite3
    import pytest
    from api.production import PageTransfer, import_work, revisions
    from tests.test_production_learning import piece
    from pydantic import ValidationError

    path=tmp_path/"copy.db"
    payload=json.dumps(dict(step=0,rate=48000,unit="Ô",marks=[1,2],text={},
        mix=dict(piece=piece().model_dump(),sections=[dict(bars=12,shape="full",from_=1,**{"from":1})],
                 pan=[0]*6,gain=[0]*6,synth={})))
    def transfer(last:str)->PageTransfer:
        return PageTransfer(profile="Mai",project="Mix",lane="pop",pages=[payload,last])
    for bad in ["{}",payload.replace('"bars": 12','"bars": 999999')]:
        with pytest.raises(ValidationError):
            transfer(bad)
    item=transfer(payload)
    key=import_work(path,item)
    assert len(revisions(path,key))==2
    with closing(sqlite3.connect(tmp_path/"copy.db.songs.sqlite3")) as db:
        db.execute("CREATE TRIGGER full_disk BEFORE INSERT ON production_work WHEN NEW.revision=2 BEGIN SELECT RAISE(ABORT,'full'); END")
        with pytest.raises(sqlite3.IntegrityError):
            import_work(path,item)
        assert db.execute("select count(*) from production_work").fetchone()==(2,)



def test_project_review_follows_real_clock_and_material() -> None:
    from datetime import datetime, timezone
    import json
    from api.production import PageRow, trial_reviews
    rows: list[PageRow] = []
    def add(at:int, key:str, assisted:bool=False):
        payload=json.dumps({"text":{"selfTrial":"form","trialHelp":"yes" if assisted else "no",
                                    "material":key,"reflection":"Bớt lớp trước mốc."}})
        when=datetime.fromtimestamp(at, timezone.utc).isoformat()
        rows.append(PageRow(revision=len(rows)+1,saved=when,payload=payload))
        return trial_reviews(rows)[1]
    assert not add(1,"thin").due
    assert not add(2,"thin").due
    assert not add(3,"break",True).due
    end=add(4,"full").due
    assert end==4+48*3600
    assert add(end-1,"lift").due==end
    assert add(end,"full").due==end
    assert add(end,"new").due==end+7*86400
    assert add(end+7*86400,"contrast").round==3
