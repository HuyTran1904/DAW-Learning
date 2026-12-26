from pathlib import Path
import pytest
from tools.open67 import cases
from api.coaching import coach,Question
from coach import knowledge as kb


def test_bank() -> None:
    assert len({q for _,q in cases()})==150
    assert sum(sid=="-" for sid,_ in cases())==15
    assert {sid for sid,_ in cases()}-{"-"} <= {r["id"] for r in kb.catalog()}


@pytest.mark.parametrize("q",[q for sid,q in cases() if sid=="-"])
def test_insufficient_evidence(tmp_path:Path,q:str)->None:
    answer=coach(Question(question=q,daw="FL Studio"),root=tmp_path)
    assert not answer.sources and not answer.clips and answer.scope!="knowledge"


def test_source_revision(tmp_path:Path)->None:
    answer=coach(Question(question="Quantizer trong FL Studio"),root=tmp_path)
    src=answer.sources[0]
    assert src.revision and src.checked and src.section
    kb.remove(src.id.split(":")[0],tmp_path)
    assert src.id not in {s.id for s in coach(Question(question="Quantizer trong FL Studio"),root=tmp_path).sources}
