from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
from uuid import uuid4

import pytest
pytest.importorskip("fastapi")
from api import classroom as c
from api.rewards import summary, clap_passed
from coach.restore import restore
from coach.settings_ui import checked_backup
from coach.weekly import LOCAL_ZONE

START=datetime(2026,12,19,23,59,tzinfo=LOCAL_ZONE)


def edit(path: Path, tick: int) -> c.Submission:
    draft=c.library(path).draft
    draft.step=1
    draft.score.notes[-1].tick=tick
    return c.Submission(attempt_id=uuid4(),lesson="midi_edit",exercise="clap",
                        content=1,draft=c.save(path,draft))


def test_rewards(tmp_path: Path) -> None:
    path=tmp_path/"v2.sqlite3"
    c.migrate(path)
    assert not c.submit(path,edit(path,7800),now=START).practiced
    assert c.submit(path,edit(path,6600),now=START).xp==5
    item=edit(path,7200)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda x:c.submit(path,x,now=START),[item,item]))
    assert results[0]==results[1] and results[0].xp==5
    assert not c.submit(path,edit(path,7200),now=START).practiced
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT exercise,passed FROM classroom_practice ORDER BY rowid").fetchall()==[("clap/1",0),("clap/1",1)]
        assert clap_passed(db, "2026-12-19")
        assert not clap_passed(db, "2026-12-20")
        assert db.execute("SELECT count(*) FROM classroom_schedule").fetchone()==(1,)
    second=START+timedelta(minutes=2)
    assert c.submit(path,edit(path,8400),now=second).xp==0
    assert c.submit(path,edit(path,7200),now=second).xp==0
    third=second+timedelta(days=1)
    edit(path,6600)
    assert c.submit(path,edit(path,7200),now=third).xp==5
    snapshot=tmp_path/"snapshot.sqlite3"
    snapshot.write_bytes(checked_backup(path)[0])
    copy=tmp_path/"copy.sqlite3"
    restore(snapshot,copy)
    for file in (path,copy):
        with closing(sqlite3.connect(file)) as db:
            s=summary(db,third.date())
            assert s.total==15 and s.best==s.streak==s.days==3
            assert len(s.achievements)==4 and len(s.awards)==3
            assert summary(db,third.date()+timedelta(days=1)).streak==3
            assert summary(db,third.date()+timedelta(days=2)).streak==0


def test_rollback(tmp_path: Path) -> None:
    path=tmp_path/"v2.sqlite3"
    c.migrate(path)
    item=edit(path,7200)
    with closing(sqlite3.connect(path)) as db:
        db.execute("""CREATE TRIGGER fail BEFORE INSERT ON classroom_xp BEGIN
                    SELECT RAISE(ABORT,'fixture'); END""")
        with pytest.raises(sqlite3.IntegrityError):
            c.submit(path,item,now=START)
        assert db.execute("SELECT count(*) FROM classroom_attempts").fetchone()==(0,)
        assert db.execute("SELECT count(*) FROM classroom_practice").fetchone()==(0,)
        assert c.current(db)==item.draft
        db.execute("DROP TRIGGER fail")
    assert c.submit(path,item,now=START).xp==10
