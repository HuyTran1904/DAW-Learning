from pathlib import Path
from uuid import uuid4
from api.classroom import Note
from api.foundation_drills import TONICS
from api.foundation_journal import journal, identity
from api.foundation_piece import PieceData, PieceBar, PracticeClip, assess, milestones
from tests.test_foundation_journal import write, BOOK


def scale(seed: int):
    req=write(seed,"scale")
    req.answer.values=([TONICS[seed%7]+i for i in (0,2,4,5,7,9,11,12)]
                       if seed>=2000 else [2,2,1,2,2,2,1])
    return req


def test_formula_not_keyboard(tmp_path: Path) -> None:
    db=tmp_path/"a.db"
    journal(db,scale(2),10)
    r=journal(db,scale(4),20)[3]
    assert not r.due and not r.independent
    assert identity("scale",2)==identity("scale",4)
    assert r.formulas==1
    for seed in [2000,2002]:
        assert journal(db,scale(seed),seed)[3].last.feedback.code=="ok"
    r=journal(db,BOOK,2010)[3]
    assert r.independent==2 and r.due==2002+172800
    h=scale(2004)
    h.action="hint"
    h.answer.hint=1
    journal(db,h,2020)
    assert journal(db,scale(2004),2030)[3].independent==2


def piece() -> PieceData:
    return PieceData(bars=[PieceBar(kick=1,clap=2,bass=[1,0,0,0],harmony=[1,4][i%2],melody=[0]*4)
                           for i in range(16)], tonic=0,minor=False,bpm=96,cursor=0,support="blank",
                     rationale="Giữ Đô",repair="",change_bar=2,compared=False,fl=False,checked=False,wave=None,matches=False)


def clip(layer: str, notes: list[int]) -> PracticeClip:
    return PracticeClip(layer=layer,notes=[Note(track="Piano",pitch=p,tick=0,length=1800,velocity=44) for p in notes])


def test_voicing_counts_as_music() -> None:
    d=piece()
    e=assess(d,None)
    assert e[5].observed and milestones(d,None,e)[2].observed
    for i,b in enumerate(d.bars):
        b.clip=clip("voicing",[53,57,60] if i%2 else [48,52,55])
        b.harmony=0
    other=assess(d,None)
    assert other[5].observed and milestones(d,None,other)[2].observed
    d.bars[0].clip=clip("voicing",[52,55,60])
    assert milestones(d,None,assess(d,None))[2].observed
    d.bars[0].clip=clip("voicing",[52,56,60])
    assert not milestones(d,None,assess(d,None))[2].observed


def test_experiment_does_not_reset(tmp_path: Path) -> None:
    path=tmp_path/"b.db"
    journal(path,write(1),1)
    t=journal(path,write(2),2)[1].due
    bad=write(2001)
    bad.answer.values=[0]*16
    row=journal(path,bad,t-1)[1]
    assert row.due==t and row.round==1
    bad=write(3)
    bad.mode="exam"
    bad.answer.values=[0]*16
    row=journal(path,bad,t)[1]
    assert row.due==t+86400 and "Cần củng cố" in row.stage
    assert journal(path,bad,t+2)[1].due==row.due
    assert journal(path,BOOK,t+86400)[1].ready


def test_line_and_rhythm_evidence(tmp_path: Path) -> None:
    from api.foundation_piece import pieces, PieceWrite
    d=piece()
    d.bars[0].clip=clip("line",[60])
    d.bars[1].clip=clip("line",[62])
    path=tmp_path/"clips.sqlite3"
    for rev in (0,1):
        if rev:
            d.bars[1].clip=clip("line",[64])
        pieces(path,PieceWrite(**BOOK.model_dump(),revision=rev,submitted=False,
            data=d,operation=str(uuid4())))
    take=pieces(path,BOOK)[1]
    assert take.milestones[1].observed and "62 → 64" in take.milestones[1].facts
    for b in d.bars[:8]:
        b.kick=b.clap=0
        b.clip=PracticeClip(layer="rhythm",notes=[
            Note(track="Clap",pitch=39,tick=t,length=120,velocity=v) for t,v in [(0,88),(1320,54)]])
    assert milestones(d,None,assess(d,None))[0].observed



def test_six_decisions_and_backup(tmp_path: Path) -> None:
    from api.production import explore,DeepTask,PageWrite,PageKey,revisions
    from api.backups import backup,recover
    from api.classroom import migrate, Conflict
    import pytest
    for t in range(6):
        for j in range(6):
            q=DeepTask(topic=t,variant=j,guide=False,attempts=[])
            lesson=explore(q)
            assert not lesson.feedback and not lesson.correct
            for sound in lesson.examples:
                assert all(n.tick+n.length<=sound.beats*480 for n in sound.notes)
    q=DeepTask(topic=2,variant=1,guide=False,attempts=[4,4,4,4,3,1])
    assert explore(q).correct
    q.flat=True
    q.attempts=[2,2,2,2,3,1]
    assert explore(q).correct
    p=tmp_path/"local.db"
    migrate(p)
    k=PageKey(**BOOK.model_dump(),lane="theory-2")
    w=PageWrite(**k.model_dump(),operation=str(uuid4()),revision=0,payload=q.model_dump_json())
    assert len(revisions(p,w))==len(revisions(p,w))==1
    with pytest.raises(Conflict):
        revisions(p,w.model_copy(update={"operation":str(uuid4())}))
    blob=backup(p)
    out=recover(tmp_path,blob,recover(tmp_path,blob,"").digest)
    assert revisions(tmp_path/f"recovered-{out.identifier}.sqlite3",k)==revisions(p,k)

def test_fifths_keys_and_hint_reference(tmp_path: Path) -> None:
    from api.production import explore,DeepTask,production_lessons
    q=DeepTask(topic=2,variant=1,guide=False,attempts=[4,4,4,4,3,1],
               keyboard=[62,64,65,67,69,71,73,74])
    assert not explore(q).correct
    assert "Phím 3" in explore(q).feedback[-1]
    q.keyboard[2]=66
    assert explore(q).correct
    assert len(production_lessons())==10
    req=scale(2)
    req.answer.hint=1
    req.action="hint"
    db=tmp_path/"scale.db"
    journal(db,req,1)
    result=journal(db,scale(4),2)[3]
    assert result.helped and not result.formulas and not result.independent


def test_invalid_notebook_and_lane_rejected() -> None:
    from api.production import PageWrite
    import pytest
    for lane,body in (("pop","[]"),("pop","not JSON"),("other","{}")):
        with pytest.raises(ValueError):
            PageWrite(**BOOK.model_dump(),lane=lane,payload=body,operation=str(uuid4()),revision=0)

def test_duplicate_grid_and_clip_cannot_supply_an_accent() -> None:
    from api.foundation_piece import drum_events
    d=piece()
    for b in d.bars:
        b.clap=0
        b.accent=1
        b.clip=PracticeClip(layer="rhythm",notes=[Note(track="Kick",pitch=36,tick=0,length=90,velocity=48)])
        assert drum_events(b)==[(0,90,48)]
    assert not milestones(d,None,assess(d,None))[0].observed
