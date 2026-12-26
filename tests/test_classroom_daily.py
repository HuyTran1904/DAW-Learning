from io import BytesIO
from pathlib import Path
from uuid import UUID, uuid4

import numpy as np
import pytest
import soundfile as sf

pytest.importorskip("fastapi")
from api import daily
from api.classroom import Conflict


def listen(path: Path, key: UUID) -> UUID:
    daily.trial(path,key)
    for source in ("X","B","A"):
        daily.trial(path,key,playback=daily.Playback(source=source,milliseconds=500))
    return key


def test_daily_signal_and_retries(tmp_path: Path) -> None:
    path = tmp_path / "test.sqlite3"
    key = uuid4()
    assert not daily.trial(path, key).answer
    a, b, x = [daily.wave(path, key, k) for k in "ABX"]
    assert daily.wave(path, key, "X") == x and x in (a,b)
    left, right = [sf.read(BytesIO(raw))[0] for raw in (a,b)]
    assert np.linalg.norm(left) == pytest.approx(np.linalg.norm(right), rel=1e-4)
    ratio = abs(np.fft.rfft(right) / np.fft.rfft(left))
    assert 20*np.log10(ratio[2500*4]/ratio[55*4]) == pytest.approx(-6,abs=.1)
    listen(path,key)
    guess = daily.DailyAnswer(guess="A" if x == a else "B")
    for _ in range(2):
        result = daily.trial(path, key, guess)
        assert result.correct == result.total == result.today == 1
    with pytest.raises(Conflict):
        daily.trial(path,key,daily.DailyAnswer(guess="study"))
    assert daily.trial(path,uuid4(),daily.DailyAnswer(guess="study")).total == 1


def test_day_boundary_and_recovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from api import backups, classroom
    from datetime import datetime, timezone

    path = tmp_path / "trial.sqlite3"
    classroom.migrate(path)
    key = uuid4()

    class Clock(datetime):
        hour = 16

        @classmethod
        def now(cls, tz=None) -> datetime:
            return datetime(2026, 12, 19, cls.hour, 59 if cls.hour == 16 else 0,
                            tzinfo=timezone.utc).astimezone(tz)

    monkeypatch.setattr(daily, "datetime", Clock)
    listen(path,key)
    answer = daily.DailyAnswer(guess="B")
    assert daily.trial(path, key, answer).today == 1
    Clock.hour = 17
    assert daily.trial(path, key, answer).today == 0
    assert daily.trial(path, listen(path,uuid4()), answer).today == 1
    raw = backups.backup(path)
    check = backups.recover(tmp_path, raw, "")
    copy = backups.recover(tmp_path, raw, check.digest)
    restored = tmp_path / f"recovered-{copy.identifier}.sqlite3"
    state = daily.trial(restored, key)
    assert state.total == 2 and state.today == 1 and state.guess == "B"
    assert daily.wave(restored, key, "X") == daily.wave(path, key, "X")


def test_clap_scope(tmp_path: Path) -> None:
    from sqlite3 import connect
    from contextlib import closing
    path = tmp_path / "old.sqlite3"
    key = uuid4()
    assert not daily.trial(path,key).clap
    with closing(connect(path)) as db, db:
        db.execute("CREATE TABLE classroom_practice(day TEXT,exercise TEXT,passed INTEGER)")
        db.executemany("INSERT INTO classroom_practice VALUES(?,?,?)",[
            (daily.local_day(),name,passed) for name,passed in
            [("clap/1",0),("clap/10",1),("triad/1",1),("clap",1)]])
    assert not daily.trial(path,key).clap


def test_api_evidence(tmp_path: Path) -> None:
    from fastapi.testclient import TestClient
    from api.main import create_app

    api = TestClient(create_app(tmp_path/"api.sqlite3"), base_url="http://127.0.0.1/api/v1/",
                     headers={"x-classroom":"1"})
    url = "daily/"+str(uuid4())
    other = "daily/"+str(uuid4())
    proof = {"source":"X","milliseconds":500}
    assert api.post(other+"/played",json=proof).status_code==422
    assert api.post(url).json()["heard"]==[]
    for source in "ABX":
        assert api.get(url+"/"+source).is_success
        assert api.post(url,json={"guess":"B"}).status_code==422
        assert api.post(url+"/played",json={"source":source,"milliseconds":499}).status_code==422
        for _ in range(2):
            assert api.post(url+"/played",json=dict(proof,source=source)).json()["answer"]==""
    assert api.post(other,json={"guess":"B"}).status_code==422
    first=api.post(url,json={"guess":"A"}).json()
    assert first==api.post(url,json={"guess":"A"}).json()
    assert api.post(url,json={"guess":"B"}).status_code==409
    assert api.post(other,json={"guess":"study"}).json()["today"]==1
    assert api.post(other,json={"guess":"A"}).status_code==409
    summary = api.get("home").json()["rewards"]
    assert summary["total"] == 0
    assert summary["eq_total"] == summary["eq_today"] == 1
    assert summary["eq_correct"] == first["correct"]


def test_legacy_and_wrong(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import sqlite3
    from contextlib import closing
    path=tmp_path/"old.sqlite3"
    old=uuid4()
    with closing(sqlite3.connect(path)) as db,db:
        db.execute("CREATE TABLE daily_eq_v1(id TEXT PRIMARY KEY,x TEXT,guess TEXT DEFAULT '',day TEXT DEFAULT '')")
        db.execute("INSERT INTO daily_eq_v1 VALUES (?,?,?,?)",(str(old),"A","A",daily.local_day()))
    monkeypatch.setattr(daily,"choice",lambda _: "B")
    for _ in range(2):
        state=daily.trial(path,old)
        assert state.answer=="A" and state.legacy==1 and state.total==state.today==0
    for i in range(4):
        result=daily.trial(path,listen(path,uuid4()),daily.DailyAnswer(guess="A"))
        assert result.correct==0 and result.total==i+1 and result.today==min(i+1,3)


def test_original_21_snapshot_migrates_twice(tmp_path: Path) -> None:
    from api import backups, classroom
    from contextlib import closing
    import sqlite3

    path = tmp_path / "original.sqlite3"
    classroom.migrate(path)
    draft = classroom.library(path).draft
    draft.score.notes[-1].tick = 7200
    draft.step = 1
    saved = classroom.save(path, draft)
    submission = classroom.Submission(attempt_id=uuid4(), lesson="midi_edit", exercise="clap",
                                      content=1, draft=saved)
    assert classroom.submit(path, submission).xp == 10
    key = uuid4()
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE daily_eq_v1(id TEXT PRIMARY KEY, x TEXT NOT NULL, guess TEXT DEFAULT '', day TEXT DEFAULT '')")
        db.execute("INSERT INTO daily_eq_v1 VALUES(?,?,?,?)", (str(key), "B", "A", daily.local_day()))
    raw = backups.backup(path)
    check = backups.recover(tmp_path, raw, "")
    copy = backups.recover(tmp_path, raw, check.digest)
    restored = tmp_path / f"recovered-{copy.identifier}.sqlite3"
    for _ in range(2):
        classroom.migrate(restored)
        state = daily.trial(restored, key)
        assert state.legacy == 1 and not state.total and state.answer == "B" and state.clap
        assert classroom.submit(restored, submission).xp == 10
        assert classroom.library(restored).rewards.total == 10
    with closing(sqlite3.connect(path)) as db:
        assert not db.execute("SELECT 1 FROM sqlite_master WHERE name='daily_playback'").fetchone()
