from pathlib import Path
import pytest
from api.foundation_drills import DrillSpec, task, grid
from api.foundation_piece import PieceBar, PieceData, assess
from api.foundation_journal import journal, identity
from tests.test_foundation_journal import write


def test_partial_pc_build_does_not_block_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from fastapi.testclient import TestClient
    from api import main

    dist = tmp_path / "dist"
    dist.mkdir()
    monkeypatch.setattr(main, "BUILD", dist)
    with TestClient(main.create_app(tmp_path / "test.db"), base_url="http://localhost") as client:
        assert client.get("/learn/foundation/path").status_code == 503
        assert len(client.get("/api/v1/self/units").json()) == 350
        assert client.get("/assets/test.js").status_code == 503
        (dist / "assets").mkdir()
        (dist / "assets" / "test.js").write_bytes(b"export {}")
        (dist / "index.html").write_bytes(b"<title>PC</title>")
        assert client.get("/learn/foundation/path").content == b"<title>PC</title>"
        assert client.get("/assets/test.js").content == b"export {}"


def test_grid_prompt_does_not_reveal_solution() -> None:
    assert [i+1 for i, n in enumerate(grid(1)) if n] == [1, 5, 12]
    for skill in ("ear", "grid", "interval", "scale", "chord", "repair"):
        p = task(DrillSpec(skill=skill, seed=1))
        assert not any(h in p.task for h in p.hints)
        assert "1 dài 2" not in p.task


def test_more_than_legacy_bank(tmp_path: Path) -> None:
    for n in range(1, 16):
        req = write(n, "ear")
        req.action = "hint"
        req.answer.hint = 1
        row = journal(tmp_path / "new.db", req, n)[0]
    assert identity("ear", row.seed) not in {identity("ear", s) for s in range(16)}
    assert row.round == 0


def test_sparse_contrast_is_not_development() -> None:
    blank = PieceBar(kick=0, clap=0, bass=[0]*4, harmony=0, melody=[0]*4)
    bars = [blank]*16
    bars[0] = PieceBar(kick=1, clap=2, bass=[1]*4, harmony=1, melody=[3]*4)
    bars[8] = bars[0].model_copy(update={"harmony":4})
    d = PieceData(bars=bars, tonic=0, minor=False, bpm=96, cursor=8, support="blank",
        rationale="Cố ý để nghỉ",repair="",change_bar=9,compared=False,fl=False,checked=False,wave=None,matches=False)
    evidence=assess(d, None)[0]
    assert not evidence.observed
    assert "2–8" in evidence.detail and "10–16" in evidence.detail

def test_old_grid_is_flagged_but_due_survives(tmp_path: Path) -> None:
    from api.foundation_journal import plan
    from tests.test_foundation_journal import BOOK
    path = tmp_path / "history.db"
    journal(path, write(1), 10)
    events = journal(path, write(2), 20)[1].recent
    old = [e.model_copy(update={"version":1}) for e in events]
    row = plan("grid",old,now=21)
    assert row.confirmation and row.due == 20 + 48*3600
    assert not row.ready and plan("grid",old,now=row.due).ready
    hint=write(3)
    hint.action="hint"
    hint.answer.hint=1
    current=journal(path,hint,40)[1]
    assert current.round == 1 and current.stage.startswith("Đúng độc lập")
    assert journal(path,BOOK,41,23)[1].assisted


def test_server_reserves_material_before_due(tmp_path: Path) -> None:
    from api.foundation_journal import plan
    path=tmp_path/"early.db"
    journal(path,write(1,"ear"),1)
    row=journal(path,write(2,"ear"),2)[0]
    events=row.recent.copy()
    for seed in [*range(3,16),*range(1000,1190),*range(2000,2096)]:
        from api.foundation_drills import grade
        req=write(seed,"ear")
        events.append(events[-1].model_copy(update={"request":req,"feedback":grade(req.answer),"at":3}))
    before=plan("ear",events,now=row.due-1)
    assert before.exhausted and not before.ready
    due=plan("ear",events,now=row.due)
    assert not due.exhausted and due.ready and due.seed in (1190,1191)
    quick=plan("ear",events,now=row.due,selected=4000)
    assert quick.seed==due.seed


def test_next_prompt_skips_opened_content_without_scoring(tmp_path: Path) -> None:
    path=tmp_path/"preview.db"
    viewed=set()
    seed=1
    for _ in range(45):
        question=write(seed,"interval")
        question.action="view"
        viewed.add(identity("interval",seed))
        row=journal(path,question,1)[2]
        assert row.last is None and not row.independent and not row.due and not row.helped
        assert identity("interval",row.seed) not in viewed
        seed=row.seed

def test_legacy_event_shape_and_backup_twice(tmp_path: Path) -> None:
    import sqlite3
    import json
    from api.classroom import migrate
    from api.backups import backup, recover
    from tests.test_foundation_journal import BOOK
    path = tmp_path / "old.db"
    migrate(path)
    journal(path,write(1),10)
    journal(path,write(2),20)
    db = sqlite3.connect(str(path)+".songs.sqlite3")
    with db:
        for op, body in db.execute("SELECT operation,body FROM foundation_log").fetchall():
            old = json.loads(body)
            old["version"] = 1
            old["request"].pop("mode",None)
            db.execute("UPDATE foundation_log SET body=? WHERE operation=?", (json.dumps(old),op))
    db.close()
    blob = backup(path)
    result = recover(tmp_path,blob,recover(tmp_path,blob,"").digest)
    copy = tmp_path / f"recovered-{result.identifier}.sqlite3"
    for _ in range(2):
        migrate(copy)
        row = journal(copy,BOOK,30)[1]
        assert row.confirmation and row.due==20+48*3600 and len(row.recent)==2
    row=journal(copy,write(3),row.due)[1]
    assert not row.confirmation and row.round==2
    assert journal(path,BOOK,30)[1].confirmation

def test_loop_and_contrast_do_not_grade_taste() -> None:
    b = PieceBar(kick=1, clap=10, bass=[1,0,0,0], harmony=1, melody=[3,0,0,0])
    d = PieceData(bars=[b]*16, tonic=0, minor=False, bpm=88, cursor=0, support="blank",
        rationale="",repair="",change_bar=9,compared=False,fl=False,checked=False,wave=None,matches=False)
    first=assess(d,None)
    assert not first[0].observed and "Lặp nguyên" in first[0].detail
    d.bars[8]=b.model_copy(update={"clap":2})
    second=assess(d,None)
    assert second[0].observed and "Khác phần đầu ở ô 9" in second[1].detail
    assert "chưa có" in second[2].detail and not second[-1].observed
    assert second[2].focus == 9 and "So với ô 1, ô 9" in second[2].detail
    assert "giữ lớp này" in second[2].detail
    d.transition=5
    third=assess(d,None)
    assert third[0].focus==4 and "Khác phần đầu ở ô 9" in third[1].detail
    assert third[2].focus == 5 and "So với ô 1, ô 5" in third[2].detail


def test_path_examples_and_links() -> None:
    from api.foundation import learning_path
    from api.selfstudy import catalog
    units=catalog()
    items=learning_path()
    assert len(items)==12
    for lesson in items:
        assert lesson.unit in units and lesson.choices[lesson.correct]
        for example in lesson.examples:
            assert all(0<=n.tick<n.tick+n.length<=example.beats*480 for n in example.notes)
            assert all(48<=n.pitch<=83 for n in example.notes if n.track=="Piano")


def test_voicing_range_and_inversion() -> None:
    from api.foundation import voicing, CHORDS, SCALES
    for tonic in range(12):
        for mode in range(len(SCALES)):
            for degree in range(1,8):
                for q, shape in enumerate(CHORDS.values()):
                    base=voicing(tonic,mode,degree,q,0)
                    for inv in range(len(shape) or 3):
                        v=voicing(tonic,mode,degree,q,inv)
                        assert v.pitches==sorted(v.pitches) and 48<=min(v.pitches)<=max(v.pitches)<=83
                        assert v.pitches[0]%12==base.pitches[inv]%12
    assert voicing(0,0,2).pitches==[50,53,57]

def test_complete_bank() -> None:
    from api.foundation_drills import (COUNTS,BASIC,DrillAnswer,check,TONICS,SPELLINGS,INTERVALS,
                                       recognize, target, repair, chord_goal)
    def answer(k:str,s:int,v:list[int],other:list[int]|None=None)->str:
        return check(DrillAnswer(skill=k,seed=s,hint=0,values=v,other=other or [],listening="heard"))[0]
    for skill,count in BASIC.items():
        for s in range(3000,3000+count):
            q,correct=recognize(skill,s)
            assert len(q.choices)==2
            assert answer(skill,s,[correct])=="ok" and answer(skill,s,[1-correct])=="choice"
    for skill,count in COUNTS.items():
        ids=set()
        for s in range(2000,2000+count):
            ids.add(identity(skill,s))
            root=TONICS[s%7]
            prompt=task(DrillSpec(skill=skill,seed=s))
            for example in prompt.sounds:
                assert all(0<=n.tick<n.tick+n.length<=example.beats*480 for n in example.notes)
            if skill=="grid":
                v=grid(s)
                assert all(i+n<=16 and not any(v[i+1:i+n]) for i,n in enumerate(v) if n)
                assert answer(skill,s,v)=="ok"
            if skill=="ear":
                pos,_=target(s)
                assert answer(skill,s,[1+pos//4,1+pos%4])=="ok"
            if skill=="interval":
                root,d,number,quality,spelling=INTERVALS[s-2000]
                assert 48<=root+d<=83
                names="Đô Rê Mi Fa Sol La Si".split()
                values=[0,2,4,5,7,9,11]
                idx=names.index(spelling.rstrip("♭♯"))
                assert (idx-values.index(root%12))%7==((number-1)*(1 if d>=0 else -1))%7
                assert (values[idx]+int("♯" in spelling)-int("♭" in spelling))%12==(root+d)%12
                v=[root+d,(d>0)-(d<0),abs(d),SPELLINGS.index(spelling)]
                assert answer(skill,s,v)=="ok"
                assert answer(skill,s,v[:3]+[-9])=="notation"
            if skill=="repair":
                ns,j=repair(s)
                assert ns==[root+i for i in [0,3,5,7]]
                assert answer(skill,s,[j+1,ns[j]])=="ok"
            if skill=="scale":
                v=[root+n for n in [0,2,4-s%2,5,7,9-s%2,11-s%2,12]]
                assert answer(skill,s,v)=="ok"
                v[3]+=1
                assert answer(skill,s,v)=="step"
            if skill=="chord":
                mode,i,inv,exact=chord_goal(s)
                scale=[root+n for n in [0,2,4-(mode>0),5,7,9-(mode>0),11-(mode==1)]]
                triad=[scale[(i+n)%7] for n in (0,2,4)]
                bass=triad[inv]
                first=[n+12 if n<bass else n for n in triad]
                if max(first)>83:
                    first=[n-12 for n in first]
                assert 48<=min(first)<=max(first)<=83
                common=first[1]
                other=[common,first[2],scale[(i+6)%7]]
                v=[triad[0]%12,*first]
                assert answer(skill,s,v,other)=="ok"
                moved=[common-12,first[2]-12,other[2]]
                if min(moved)>=48:
                    assert answer(skill,s,v,moved)==("hold" if exact else "ok")
        assert len(ids)==count
    assert {t[-1] for t in INTERVALS if t[0]==60 and t[1]==6}=={"Fa♯","Sol♭"}


def test_rhythm_grades_match_actual_onsets_and_lengths() -> None:
    """Reconstruct responses from the playback payload, without the answer generator."""
    from api.foundation_drills import DrillAnswer, check

    for seed in [*range(20), *range(1000,1128), *range(2000,2064)]:
        sound, = task(DrillSpec(skill="grid", seed=seed)).sounds
        assert sound.beats == 4 and len(sound.notes) == 3
        cells = [0]*16
        end = 0
        for n in sorted(sound.notes, key=lambda x: x.tick):
            assert end <= n.tick and n.tick % 120 == 0 and n.length in (120,240)
            end = n.tick+n.length
            assert end <= sound.beats*sound.ppq
            cells[n.tick//120] = n.length//120
        a = DrillAnswer(skill="grid",seed=seed,values=cells,hint=0,listening="heard")
        assert check(a)[0] == "ok"
        i = next(j for j,n in enumerate(cells) if n)
        a.values[i] = 3-cells[i]
        assert check(a)[0] == "duration"

    for seed in [*range(16), *range(1000,1192), *range(2000,2096)]:
        ref, edited = task(DrillSpec(skill="ear", seed=seed)).sounds
        assert [n for n in ref.notes if n.track=="Kick"] == [n for n in edited.notes if n.track=="Kick"]
        before, after = [{n.tick for n in x.notes if n.track=="Clap"} for x in (ref,edited)]
        original, = before-after
        moved, = after-before
        assert original % 480 == 0 and abs(original-moved)==120
        bar, beat = divmod(original//480,4)
        a = DrillAnswer(skill="ear",seed=seed,values=[bar+1,beat+1],hint=0,listening="heard")
        verdict, detail = check(a)
        assert verdict=="ok" and ("sớm" if moved<original else "trễ") in detail
        a.values[1]=1+(beat+1)%4
        assert check(a)[0]=="beat"


def test_short_listening() -> None:
    from api.foundation_drills import listening, check, DrillAnswer
    for section in range(10):
        counts=[0,0]
        for j in range(14):
            seed=4000+14*section+j
            q,correct=listening(seed)
            counts[correct]+=1
            assert {x.label for x in q.sounds} <= {"A","B"}
            assert len({x.beats for x in q.sounds})==1
            a=DrillAnswer(skill="ear",seed=seed,hint=0,values=[correct],listening="pending")
            assert check(a)[0]=="unheard"
            a.listening="heard"
            assert check(a)[0]=="ok"
            a.values=[1-correct]
            assert check(a)[0]=="choice"
            if section==9:
                a1,b1=[x.notes for x in q.sounds]
                assert a1[:-1]==b1[:-1]
                assert (a1[-1].pitch!=b1[-1].pitch)==(correct==0)
                assert (a1[-1].tick!=b1[-1].tick)==(correct==1)
        assert counts==[7,7]

def test_milestones_are_grid_evidence_only() -> None:
    from api.foundation_piece import milestones
    b=PieceBar(kick=1,clap=2,bass=[1,0,0,0],harmony=1,melody=[1,2,3,1])
    d=PieceData(bars=[b]*16,tonic=0,minor=False,bpm=96,cursor=3,support="blank",
        rationale="",repair="",change_bar=4,compared=False,fl=False,checked=False,wave=None,matches=False)
    prior=d.model_copy(deep=True)
    assert not any(m.observed for m in milestones(d,None,assess(d,None)))
    d.bars[3]=b.model_copy(update={"accent":1,"harmony":4,"melody":[1,2,3,2]})
    assert [m.observed for m in milestones(d,prior,assess(d,prior))]==[True,True,True,True,False,False]
    d.bpm=120
    assert milestones(d,prior,assess(d,prior))[-1].observed
    assert not milestones(d,prior,assess(d,prior))[-2].observed

def test_view_never_changes_attempts_and_the_previous_book_stays_separate(tmp_path: Path) -> None:
    path=tmp_path/"view.db"
    opened=write(1)
    opened.action="view"
    plan=journal(path,opened,1)[1]
    assert plan.viewed and plan.last is None and not plan.independent
    journal(path,write(1),2)
    req=write(1)
    req.project="other"
    new=journal(path,req,3)[1]
    assert new.current and new.current.attempt==1 and new.current.request.project=="other"
    assert new.independent==1 and not new.due
    # Same tonic, free voicing, ii and exact common pitch in both rotations.
    assert identity("chord",1)==identity("chord",2325)
