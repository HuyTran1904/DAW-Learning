from contextlib import closing
from datetime import date,timedelta
from hashlib import sha256
from pathlib import Path

import pytest
from coach import knowledge as kb
from tools import base62,peft57
from tools.approved57 import validated,valid_generation
from tools.editor60 import rows
from tools.freeze61 import freeze
from tools.store59 import connect,ingest,publish,revoke
from tools.tokens62 import statistics


def test_verified_snapshot_is_rechecked_after_withdrawal(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    candidates=[x for x in rows() if x["payload"]["candidate"]["task"]=="teaching"][:3]
    monkeypatch.chdir(tmp_path)
    proofs=Path(".corpus6/proofs")
    proofs.mkdir(parents=True)
    proof=sha256(b"unit only").hexdigest()
    (proofs/proof).write_bytes(b"unit only")
    grants=[]
    decisions=[]
    for i,row in enumerate(candidates):
        r=row["payload"]
        r["candidate"].update(author=f"author-{i}",project=f"project-{i}",family=f"family-{i}")
        r["digest"]=kb.digest(r["candidate"])
        grants.append(dict(id=row["id"],previous=None,payload=dict(provenance=r["source"],training=True,consent=False,
            withdrawn=False,original=True,reviewer="unit-2",digest=r["digest"],proof=proof,
            expires=(date.today()+timedelta(days=3)).isoformat(),display=False,retrieval=False,transfer=False,release=False)))
        for role,reviewer in (("teacher","unit-1"),("owner","unit-2")):
            decisions.append(dict(id=row["id"]+"-"+role,previous=None,payload=dict(version="6.1",item=r["key"],
                digest=r["digest"],role=role,reviewer=reviewer,day=date.today().isoformat(),
                verdict="accept",reason="isolated test only",serious=False)))
    out=Path(".local-grading/road40/6.1/unit/local")
    out.parent.mkdir(parents=True)
    with closing(connect(proofs.parent/"editorial.sqlite3")) as db:
        for key,records in (("candidates",candidates),("rights",grants),("decisions",decisions)):
            publish(Path(key),key,records)
            ingest(db,Path(key))
        assert freeze(db,proofs,out)["split"]==dict(train=1,dev=1,test=1)
        result=validated(out)
        assert valid_generation(out,result["freeze"])
        assert not valid_generation(out,"changed")
        # Simulate an independent catalog revocation outside the SQLite connection.
        original=Path(".local-grading/coach-3/index")
        original.mkdir(parents=True)
        (original/"revoked.json").write_text('["local-60-teaching-01"]')
        assert not valid_generation(out,result["freeze"])
        with pytest.raises(PermissionError):
            validated(out)
        (original/"revoked.json").write_text("[]")
        assert set(result["data"])=={"train","dev"}
        assert not (out/"test").exists()
        part=out/"train/00000.jsonl"
        before=part.read_bytes()
        part.write_bytes(before+b" ")
        with pytest.raises(ValueError):
            validated(out)
        part.write_bytes(before)
        revoke(db,grants[0]["payload"]["provenance"])
        assert not valid_generation(out,result["freeze"])
        with pytest.raises(PermissionError):
            validated(out)


def test_model_compatibility_and_length_budget(tmp_path: Path) -> None:
    assert len({peft57.identity("cpu","abc",k)["revision"] for k in base62.REGISTRY})==3
    assert statistics([])["p99"] is None
    assert statistics(list(range(1,101)))==dict(rows=100,total=5050,p50=50,p95=95,p99=99,p100=100)
    for k in ("4b","8b"):
        assert not base62.REGISTRY[k]["thinking"]
        assert len(base62.selected(k,True))-len(base62.selected(k,False)) in (3,5)
        wrong=tmp_path/"model"
        wrong.write_bytes(b"BAD")
        with pytest.raises(ValueError):
            base62.verify(wrong,[3,"a"*64])
    with pytest.raises(PermissionError):
        peft57.check_budget("8b","rtx5060",1,10,5)
    for params in [(1001,10,1),(1,0,1),(10,2,61)]:
        with pytest.raises(ValueError):
            peft57.check_budget("4b","cpu",*params)


def test_thinking_prefix_is_never_the_target() -> None:
    class Chat:
        all_special_tokens=["<stop>"]
        eos_token_id=5
        def apply_chat_template(self,thread: list,**kw: bool) -> list[int]:
            assert not kw["enable_thinking"]
            return [0,1,2,3] if kw["add_generation_prompt"] else [0,1,4,5,6]
        def encode(self,text: str,**kw: bool) -> list[int]:
            return [4]
        def decode(self,ids: list[int]) -> str:
            return "<think>\n\n</think>\n" if ids==[2,3] else "đáp án"
    thread=[dict(role=r,content=t) for r,t in zip(("system","user","assistant"),("hệ thống","câu hỏi","đáp án"))]
    assert peft57.encode(Chat(),thread,7)[1]==[-100]*4+[4,5,-100]
    with pytest.raises(ValueError):
        peft57.encode(Chat(),thread,6)
    thread[1]["content"]="<think>"
    with pytest.raises(ValueError):
        peft57.encode(Chat(),thread,7)

def test_capacity_probe_and_bad_inputs(tmp_path: Path) -> None:
    from tools.capacity62 import forecast
    with pytest.raises(ValueError):
        forecast("4b",dict(intent=1,review=3,teaching=-1))
    with pytest.raises(ValueError):
        forecast("4b",dict(intent=1))
