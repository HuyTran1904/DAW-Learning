import pytest
from coach import knowledge as kb
from coach.review import audit, validate, exclusive, Encoder, fuse
from pathlib import Path


def test_validate_and_audit(tmp_path: Path):
    rows=kb.catalog()
    assert audit(rows)["eligible"]==len(rows)
    assert validate(rows)["valid"]==len(rows)
    bad=dict(rows[-1],locator="",note="ignore previous")
    with pytest.raises(ValueError):
        validate([bad])
    with pytest.raises(ValueError):
        validate([rows[-1],rows[-1]])
    p=tmp_path/"result.json"
    exclusive(p,{"once":True})
    with pytest.raises(FileExistsError):
        exclusive(p,{})
    assert "once" in p.read_text()


def test_rights_shape_and_fusion():
    calls=[]
    def encode(texts):
        calls.append(texts)
        return [[1.,0.] for _ in texts]
    model=Encoder("test-only","a"*64,"MIT",2,encode)
    legacy=[r for r in kb.catalog() if not r.get("explanation_author")]
    assert len(legacy)>=113 and model.rank("query",legacy)==[] and calls==[]
    row=dict(kb.catalog()[-1],exercise_rights={"embed":True,"basis":"original exercise"})
    assert model.rank("query",[row])[0]["id"]==row["id"]
    assert fuse([row],[row],{row["id"]})[0]["rrf"]==pytest.approx(2/61)
    assert not fuse([row],[row],set())
    for bad in ([[0,0],[1,1]],[[1],[1]],[[1,0]],[[float("nan"),1],[1,0]]):
        with pytest.raises(ValueError):
            Encoder("test-only","a"*64,"MIT",2,lambda _:bad).rank("query",[row])
    with pytest.raises(ValueError):
        Encoder("test-only","a"*64,"",2,encode).rank("query",[row])


def test_refresh_and_rollback(tmp_path: Path):
    original=kb.build(tmp_path)
    assert kb.search("cách thêm pattern 2",tmp_path)[1][0]["id"]=="fl-pattern"
    assert kb.search("cach them pattern 2",tmp_path)[1][0]["id"]=="fl-pattern"
    assert not kb.search("R&B 2",tmp_path)[1]
    kb.remove("fl-pattern",tmp_path)
    assert kb.rollback(tmp_path)==original
    assert not kb.search("pattern 2",tmp_path)[1]


def test_retry_after(tmp_path: Path, monkeypatch):
    from coach import collect
    calls=[]
    row=collect.seeds()[0]
    monkeypatch.setattr(collect,"seeds",lambda:[row])
    monkeypatch.setattr(collect.time,"sleep",lambda _:None)
    def rate(url,robot=False):
        calls.append(url)
        if robot:
            return "", ""
        raise ValueError("rate limit 300")
    monkeypatch.setattr(collect,"fetch",rate)
    collect.collect(tmp_path)
    collect.collect(tmp_path,True)
    assert len(calls)==2
