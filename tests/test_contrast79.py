from hashlib import sha256
import pytest
from tools.contrast79 import INTENT,LESSONS,REVIEWS,PROMPT,data,Lost
from coach.review76 import guide
from coach.rubric75 import compare,decode
from tests.test_rubric75 import example


def test_fixed_controls()->None:
    assert len(INTENT)==len(LESSONS)==len(REVIEWS)==20
    assert sha256(data([INTENT,LESSONS,REVIEWS,PROMPT])).hexdigest()=="8ff1c2c41252fa653595d7a6154559aaec67f9fbeeeada8961ff02e36e11ed44"


@pytest.mark.parametrize("kind",["voices","hook","hats"])
def test_only_local_control_tags(kind:str)->None:
    client=Lost(cpu_only=True)
    rows=compare(kind,decode(example(kind)),None)
    for tag in ("qwen2.5:0.5b","qwen3:4b-instruct-2507-q4_K_M"):
        trace,k,text=guide(kind,rows,"a"*20,"goal","limit",True,True,client,tag)
        assert trace.status=="fallback" and trace.calls==0 and not trace.applied_field
        assert k in {r.id for r in rows} and text
    with pytest.raises(ValueError):
        guide(kind,rows,"a"*20,"goal","limit",True,True,client,"remote")
