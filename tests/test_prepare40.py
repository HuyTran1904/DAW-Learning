import pytest
from pydantic import ValidationError
from tools.prepare40 import Candidate, Permission, audit


def sample() -> Candidate:
    return Candidate(source_set="original",lesson="beat",author="writer-a",project="study",family="grid",
        provenance="exercise-a",request="Nghe clap trễ thế nào?",goal="Nhận ra mốc lệch",
        readings=[dict(criterion="beat",value=25.,unit="ms",method="grid",window="ô đầu")],
        approved_answer="So clap với click ở ô đầu.",reviewer_feedback="Nêu hướng dịch.",
        revision="Thử đưa clap sớm hơn trên bản sao.",recheck="Đo lại cùng tempo.",
        references=[],split="train",approved=True)


def grant() -> Permission:
    return Permission(provenance="exercise-a",training=True,consent=False,withdrawn=False,original=True,reviewer="test")


@pytest.mark.parametrize("field",["lesson","author","project","family","approved_answer","request"])
def test_linked_examples_must_share_split(field: str) -> None:
    row=sample()
    changes={k:"alternative" for k in ("lesson","author","project","family","approved_answer","request","provenance")}
    changes[field]=getattr(row,field)
    other=row.model_copy(update={**changes,"split":"dev"})
    report=audit([row,other],[grant(),grant().model_copy(update={"provenance":"alternative"})],set())
    assert report["issues"]["split_leakage"]==1 and report["eligible"]==0


def test_training_is_never_implicit() -> None:
    item=sample()
    assert audit([item],[grant()],set())["exported"]==0
    for data in ({"source_set":"consented"},{"approved":False},{"references":["third-party"]},
                 {"request":"name@example.net"},{"goal":"heard.wav"},{"author":"held"}):
        assert not audit([item.model_copy(update=data)],[grant()],set())["eligible"]
    assert not audit([item],[grant()],{"exercise-a"})["eligible"]
    assert not audit([item,item],[grant()],set())["eligible"]
    assert not audit([item],[],set())["eligible"]
    with pytest.raises(ValidationError):
        Candidate.model_validate({**item.model_dump(),"source_set":"held"})
