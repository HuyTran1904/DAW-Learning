from api.foundation_drills import (DrillAnswer, DrillSpec, check, task, grid, interval,
                                   spelling, SPELLINGS, repair, target, LESSON)
from api.foundation import topics


def test_listening_lessons_hold_the_reference_constant() -> None:
    by_unit = {topic.unit_id: topic.examples for topic in topics()}
    for examples in by_unit.values():
        for sample in examples:
            for n in sample.notes:
                assert 0 <= n.tick < n.tick + n.length <= sample.beats * sample.ppq
                if n.track in ("Piano", "Bass"):
                    assert 55 <= n.pitch < 79
    assert [b.pitch - a.pitch for a, b in (x.notes for x in by_unit["F02.04"])] == [4, 3, 5, 7, -5, 12]
    question, answer = by_unit["F03.06"]
    assert question.notes[:3] == answer.notes[:3]
    assert {n.pitch % 12 for n in question.notes[:3]} == {0, 4, 7}
    assert question.notes[-1].pitch != answer.notes[-1].pitch
    solo, mixed, louder = by_unit["F05.08"]
    assert solo.notes == mixed.notes[:2]
    assert mixed.notes[2:] == louder.notes[2:]
    for i, key in enumerate(solo.notes):
        assert key.tick == mixed.notes[2 + i].tick
        assert key.velocity < louder.notes[i].velocity


def attempt(skill: str, values: list[int], seed: int=1, **extras) -> str:
    return check(DrillAnswer(skill=skill,seed=seed,values=values,hint=0,listening="heard",**extras))[0]


def test_all_sources_and_spelling() -> None:
    for skill in LESSON:
        for seed in range(42):
            x = DrillSpec(seed=seed,skill=skill)
            assert task(x)==task(x)
            assert all(0<=n.tick and n.tick+n.length<=480*t.beats for t in task(x).sounds for n in t.notes)
    for seed in range(42):
        root,d,*_=interval(seed)
        assert spelling(root,d) in SPELLINGS
    assert attempt("interval",[66,1,4,8])=="ok"
    assert attempt("interval",[66,1,4,9])=="spelling"


def test_ear_and_grid() -> None:
    pos,_=target(1)
    v=[pos//4+1,pos%4+1]
    assert attempt("ear",v)=="ok"
    assert attempt("ear",[v[0],v[1]%4+1])=="beat"
    for status in ("device","unsure","pending"):
        assert check(DrillAnswer(skill="ear",values=v,seed=1,hint=0,listening=status))[0]=="unheard"
    x=grid(1)
    assert attempt("grid",x)=="ok"
    x[0]=1
    assert attempt("grid",x)=="duration"
    x[0]=0
    assert attempt("grid",x)=="position"


def test_structure() -> None:
    assert attempt("scale",[2,1,2,2,2,2,1],0)=="step"
    assert attempt("scale",[2,2,1,2,2,2,1],0)=="ok"
    assert attempt("chord",[2,62,66,69],0)=="third"
    assert attempt("chord",[2,62,65,69],0)=="bass"
    assert attempt("chord",[2,65,69,74],0,other=[65,69,72])=="ok"
    assert attempt("chord",[9,60,64,69,72],other=[60,64,67])=="ok"
    assert attempt("chord",[9,57,60,64],other=[60,64,67])=="ok"
    assert attempt("chord",[9,57,60,64],other=[53,57,62])=="next"
    assert attempt("chord",[9,57,60,64],other=[55,59,62])=="hold"
    notes,i=repair(2)
    assert attempt("repair",[i+1,notes[i]],2)=="ok"
