import pytest
from coach.tutor import LocalOllama
from api.studies75 import feedback
from tests.test_rubric75 import example


@pytest.mark.parametrize("kind,error",[("hats",-1),("hook",240),("voices",12)])
def test_review_preserves_measurements(kind:str,error:int,monkeypatch:pytest.MonkeyPatch)->None:
    monkeypatch.setenv("DAW_DISABLE_LOCAL_MODEL","1")
    left,right=example(kind),example(kind,error)
    a=feedback(kind,left,right,False,False,LocalOllama(cpu_only=True))
    b=feedback(kind,left,right,True,True,LocalOllama(cpu_only=True))
    assert a.findings==b.findings and a.revision==b.revision
    assert a.inference.calls==b.inference.calls==0
    assert a.inference.status=="off" and b.inference.status=="fallback"
    assert a.priority==b.priority and a.advice!=b.advice
    assert a.regions==b.regions and len(a.regions)==4
