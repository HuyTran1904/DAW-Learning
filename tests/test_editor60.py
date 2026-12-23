from tools.editor60 import rows,examples,lines,measure
from tools.batch57 import Example,project,clean_example
from tools.groups59 import plan
import json


def test_measurements_and_projections() -> None:
    proposals=list(rows())
    assert len(proposals)==len({v["id"] for v in proposals})==46
    for row in proposals:
        item=Example.model_validate(row["payload"]["candidate"])
        assert clean_example(item) and not item.approved
        messages=project(item)["messages"]
        query=json.loads(messages[-2]["content"])
        assert "answer" not in query and "reviewer" not in query
        if item.task=="intent":
            assert query["prior"]==item.before and "operations" not in query
            assert not clean_example(item.model_copy(update={"proposed_answer":"{}"}))
    assert not plan([x.model_dump() for x in examples()])[1]


def test_auditable_cues() -> None:
    for row in lines("reviews"):
        actual,method,period,blob=measure(row[1])
        assert abs(actual-float(row[4]))<.00005
        assert blob[:4] in (b"RIFF",b"MThd") and method and period

def test_private_material_stays_blocked_in_json() -> None:
    item=next(examples())
    assert not clean_example(item.model_copy(update={"request":"em@domain.com"}))
    assert not clean_example(item.model_copy(update={"proposed_answer":json.dumps({"action":"change","extra":"C:\\user"})}))
