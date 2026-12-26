from copy import deepcopy
import pytest
from tools.policy69 import QUOTA,decide,targets


def ideal()->dict:
    return dict(distribution=targets(),topics=deepcopy(QUOTA["topics"]),approved=62500,distinct=62500,
                groups=True,permissions=True,tokenized=50000,tokenizer=True,independent=True,
                labels=True,split_safe=True,export=True,transfer=False)


def test_full_and_thresholds()->None:
    facts=ideal()
    assert decide(facts)["ready"]
    facts["distribution"]["review"]["train"]-=1
    assert not decide(facts)["ready"]
    facts=ideal()
    for task,n in zip(("intent","teaching","review"),(1,49998,1)):
        facts["distribution"][task]["train"]=n
    assert not decide(facts)["ready"]
    facts=ideal()
    facts["topics"].pop(next(iter(facts["topics"])))
    assert not decide(facts)["ready"]
    for side in ("test","dev"):
        v=ideal()
        v["distribution"]["intent"][side]-=1
        assert not decide(v)["ready"]


@pytest.mark.parametrize("key",["permissions","groups","split_safe","independent","labels","tokenizer","export",
                                "tokenized","approved","distinct"])
def test_revocation_leak_or_insufficient_proof(key:str)->None:
    v=ideal()
    v[key]=v[key]-1 if type(v[key]) is int else False
    assert not decide(v)["ready"]
    del v[key]
    assert not decide(v)["ready"]

def test_empty_does_not_prove_uniqueness()->None:
    assert not decide({})["checks"]["unique"]
