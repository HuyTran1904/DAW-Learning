from pathlib import Path
import json
import pytest

from tools import package57,base57,peft57,train5
from tools.approved57 import validated


def test_model_files_and_bundle_are_bound(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    fake=tmp_path/"model.safetensors"
    fake.write_bytes(b"changed")
    with pytest.raises(ValueError):
        base57.verify(fake,fake.name)
    paths=package57.FILES
    for name in paths:
        (tmp_path/name).parent.mkdir(parents=True,exist_ok=True)
        (tmp_path/name).write_bytes(Path(name).read_bytes())
    monkeypatch.chdir(tmp_path)
    bundle=Path("runs5/rehearsal bundle")
    report=package57.build(bundle)
    assert not report["transfer"] and report["weights"]==report["student_files"]==0
    extra=bundle/"other.json"
    extra.write_text("{}")
    with pytest.raises(ValueError):
        package57.verify(bundle)
    extra.unlink()
    (bundle/paths[0]).write_text("wrong version")
    with pytest.raises(ValueError):
        package57.verify(bundle)


def test_wrong_split_or_fixture_never_loads(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    for folder in ("held","runs5/rehearsals/cpu-123","runs5/test"):
        with pytest.raises(ValueError):
            validated(Path(folder))
    cp=Path("runs5/run/step-2/checkpoint").resolve()
    cp.mkdir(parents=True)
    (cp/"checkpoint.json").write_text(json.dumps({"identity":{"base":"different"}}))
    with pytest.raises(ValueError):
        peft57.read_checkpoint(cp,peft57.identity("cpu","local"))
    for command in ("fit","resume","compare","evaluate","rollback","verify"):
        monkeypatch.setattr(train5.sys,"argv",["tools.train5",command])
        assert train5.main()==2


def test_exact_assistant_mask_and_errors() -> None:
    class Control:
        all_special_tokens=["<stop>"]
        eos_token_id=3
        def apply_chat_template(self,thread: list,**kw: object) -> list[int]:
            return [0,2,3,1] if kw["add_generation_prompt"] else [0,2,3,1,9,3,0]
        def decode(self,tokens: list[int]) -> str:
            assert tokens==[9]
            return "answer"
    thread=[dict(role=r,content=t) for r,t in zip(("system","user","assistant"),("guide","question","answer"))]
    x,y=peft57.encode(Control(),thread,7)
    assert len(x)==len(y) and y==[-100,-100,-100,-100,9,3,-100]
    with pytest.raises(ValueError):
        peft57.encode(Control(),thread,6)
    for content in ("","<stop>","modified"):
        with pytest.raises(ValueError):
            peft57.encode(Control(),thread[:-1]+[dict(role="assistant",content=content)],9)

def test_incomplete_writes_and_stop_do_not_publish(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace
    monkeypatch.chdir(tmp_path)
    out=Path("runs5/job")
    out.mkdir(parents=True)
    for exc in (OSError("io"), KeyboardInterrupt()):
        with pytest.raises(type(exc)), peft57.stage_step(out,1) as staging:
            (staging/"adapter.safetensors").write_bytes(b"partial")
            raise exc
        assert not (out/"step-1/checkpoint").exists()
        assert not (out/".step-1").exists()
    monkeypatch.setattr(peft57.shutil,"disk_usage",lambda _:SimpleNamespace(free=1))
    with pytest.raises(OSError), peft57.stage_step(out,1):
        pytest.fail("no space")
    assert not list(out.iterdir())


def test_resume_rejects_changed_step_or_artifacts(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    out=Path("runs5/job").resolve()
    out.mkdir(parents=True)
    ident={"model":"unit-control"}
    with peft57.stage_step(out,1) as pending:
        for filename in ("adapter.safetensors","optimizer.safetensors"):
            (pending/filename).write_bytes(b"fixture")
        digest=peft57.checksum(pending/"adapter.safetensors")
        row=dict(identity=ident,step=1,steps=2,loss=1.0,adapter=digest,optimizer=digest)
        (pending/"checkpoint.json").write_text(json.dumps(row))
    cp=out/"step-1/checkpoint"
    assert peft57.read_checkpoint(cp,ident)==row
    (cp/"checkpoint.json").write_text(json.dumps(dict(row,step=2)))
    with pytest.raises(ValueError):
        peft57.read_checkpoint(cp,ident)
    (cp/"checkpoint.json").write_text(json.dumps(row))
    (cp/"optimizer.safetensors").write_bytes(b"changed")
    with pytest.raises(ValueError):
        peft57.read_checkpoint(cp,ident)

def test_readiness_is_a_matrix_not_a_single_exit_gate(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    prices=Path("docs/coach-roadmap/v5/prices.json").resolve()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(train5.sys,"argv",["tools.train5","readiness","--prices",str(prices)])
    assert train5.main()==0
    output=json.loads(next(Path("runs5").glob("readiness-*/report.json")).read_bytes())["report"]
    assert output["status"]["DATA_READY"]=="BLOCKED"
    assert output["decision"]=="DO_NOT_RENT"
