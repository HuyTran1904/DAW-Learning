from pathlib import Path
from uuid import uuid4
from api.classroom import migrate
from api.backups import backup, recover
from api.foundation_drills import DrillAnswer, grid, target
from api.foundation_journal import JournalWrite, journal
from api.song38 import Notebook

BOOK=Notebook(profile="test",project="first")


def write(seed:int,skill:str="grid",**extra)->JournalWrite:
    pos,_=target(seed)
    values=grid(seed) if skill=="grid" else [pos//4+1,pos%4+1]
    return JournalWrite(**BOOK.model_dump(),operation=str(uuid4()),action="check",
        answer=DrillAnswer(skill=skill,seed=seed,hint=0,listening="heard",values=values,**extra))


def test_timing_and_isolation(tmp_path:Path)->None:
    path=tmp_path/"pc.db"
    a=write(1)
    journal(path,a,10)
    journal(path,a,11)
    assert journal(path,write(1),12)[1].last.attempt==1
    t=20+48*3600
    assert journal(path,write(2),20)[1].due==t
    assert journal(path,write(1,"ear"),50)[0].due==0
    assert journal(path,BOOK.model_copy(update={"profile":"other"}))[1].last is None
    assert journal(path,BOOK.model_copy(update={"project":"another"}))[1].due==t
    assert journal(path,write(3),t-1)[1].round==1
    week=t+7*86400
    assert journal(path,write(4),t)[1].due==week
    assert journal(path,write(5),week-1)[1].round==2
    assert journal(path,write(6),week+1)[1].round==3


def test_wrong_retry_help_and_delay(tmp_path:Path)->None:
    path=tmp_path/"pc.db"
    bad=write(1)
    bad.answer.values[0]=0
    journal(path,bad,1)
    assert journal(path,write(1),2)[1].last.attempt==2
    h=write(2)
    h.action="hint"
    h.answer.hint=1
    journal(path,h,3)
    journal(path,write(2),4)
    assert not journal(path,write(3),5)[1].due
    t=journal(path,write(4),6)[1].due
    delay=write(4)
    delay.action="postpone"
    assert journal(path,delay,t)[1].due==t+86400
    bad=write(5)
    bad.answer.values[0]=0
    # A free attempt after postponement cannot cancel the review.
    assert journal(path,bad,t+86401)[1].due==t+86400
    assert journal(path,write(5),t+86402)[1].due==t+86400


def test_archive(tmp_path:Path)->None:
    path=tmp_path/"pc.db"
    migrate(path)
    old=backup(path)
    assert recover(tmp_path,old,"").digest
    state=journal(path,write(1))
    blob=backup(path)
    copy=recover(tmp_path,blob,recover(tmp_path,blob,"").digest)
    assert journal(tmp_path/f"recovered-{copy.identifier}.sqlite3",BOOK)==state

def test_v18_notebook_before_and_after(tmp_path:Path)->None:
    from api.selfstudy import history, StudyLogWrite
    from tests.study_fixtures import sample
    path=tmp_path/"v18.db"
    migrate(path)
    for unit,state in (("Z01.01","draft"),("F04.02","checked")):
        history(path,StudyLogWrite(**BOOK.model_dump(),parent=0,
            entry=sample(unit).model_copy(update={"state":state})))
    old=backup(path)
    entries=history(path,BOOK)
    saved=journal(path,write(1))
    for blob in (old,backup(path)):
        copy=recover(tmp_path,blob,recover(tmp_path,blob,"").digest)
        target=tmp_path/f"recovered-{copy.identifier}.sqlite3"
        for _ in range(2):
            migrate(target)
            assert history(target,BOOK)==entries
            assert history(target,Notebook(profile="other",project="first"))==[]
        if blob==old:
            assert journal(target,BOOK)[1].last is None
        else:
            assert journal(target,BOOK)==saved


def test_due_exact_week_after_late_review(tmp_path:Path)->None:
    path=tmp_path/"check.db"
    journal(path,write(1),100)
    due=journal(path,write(2),200)[1].due
    week=journal(path,write(3),due+300)[1].due
    assert week==due+300+7*86400
    assert journal(path,write(4),week)[1].round==3


def test_identical_interval_from_different_seeds_is_one_exercise(tmp_path: Path) -> None:
    path = tmp_path / "interval.db"
    for seed in (1, 7):
        req = write(seed)
        req.answer = DrillAnswer(skill="interval", seed=seed, values=[66, 1, 4, 8],
                                 hint=0, listening="heard")
        row = journal(path, req, seed)[2]
        assert row.last.feedback.code == "ok"
        assert row.due == 0


def test_review_skips_guided_example_and_previous_exercises(tmp_path: Path) -> None:
    path = tmp_path / "next.db"
    journal(path, write(1, "ear"), 1)
    row = journal(path, write(15, "ear"), 2)[0]
    assert row.seed == 18  # 16 repeats the example, 17 repeats 1
    assert journal(path, write(16, "ear"), row.due)[0].round == 1
    assert journal(path, write(18, "ear"), row.due)[0].round == 2


def test_finite_pool_never_turns_hints_into_independent_success(tmp_path: Path) -> None:
    path = tmp_path / "help.db"
    for seed in range(1, 16):
        req = write(seed, "ear")
        req.action = "hint"
        req.answer.hint = 1
        journal(path, req, seed)
    row = journal(path, write(999999, "ear"), 20)[0]
    assert "Đã hết đề mới" in row.stage
    assert row.round == row.due == 0
    assert 1 <= row.seed <= 999999


def test_chord_review_needs_new_key_and_self_report(tmp_path:Path)->None:
    path=tmp_path/"chord.db"

    def chord(n:int,at:int,bar:int=0):
        from api.foundation_drills import TONICS
        t=TONICS[n%7]
        notes=[(t+2)%12,t+2+(12 if n%3!=1 else 0),t+5+(12 if n%3==2 else 0),t+9]
        req=write(n)
        req.answer=DrillAnswer(skill="chord",seed=n,values=notes,other=[t+5,t+9,t+12],
                               hint=0,listening="heard",application_bar=bar)
        return journal(path,req,at)[4]

    chord(1,10)
    due=chord(2,20).due
    assert due==20+48*3600
    assert chord(8,due).round==1
    week=chord(3,due+1).due
    assert week==due+1+7*86400
    pending=chord(4,week)
    assert pending.round==2 and pending.last.feedback.code=="application"
    assert chord(4,week+1,9).round==3
