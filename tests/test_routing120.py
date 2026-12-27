from pathlib import Path

import pytest

from api.coaching import Question,coach
from coach import graph12 as g, knowledge as kb
from tools.teaching12 import CASES, evaluate


@pytest.fixture(scope="module")
def root(tmp_path_factory):
    folder=tmp_path_factory.mktemp("followup")
    kb.build(folder)
    return folder


@pytest.mark.parametrize("case",[c for c in CASES if not c.a])
def test_default_offline_actions(root,case):
    text,ok=evaluate(case,"guided",root)
    assert ok,text
    if case.expected=="missing":
        assert "MIDI" in text and "bản thu" in text


@pytest.mark.parametrize("line",(Path(__file__).parents[1]/"tools/misses12.tsv").read_text("utf8").splitlines())
def test_retrieval_regressions(root,line):
    _,gold,q=line.split("|")
    result=g.search(q,root)
    groups=[set(gold_ids.split(",")) for gold_ids in gold.split("+")]
    assert result.ranked and result.ranked[0] in set.union(*groups)
    assert all(group.intersection(result.ranked[:3]) for group in groups)
    assert all(group.intersection(r["id"] for r in result.rows) for group in groups)


@pytest.mark.parametrize("graph,agent",[(False,False),(False,True),(True,False),(True,True)])
def test_audio_claim_guard(root,monkeypatch,graph,agent):
    monkeypatch.setenv("DAW_GRAPH12",str(int(graph)))
    monkeypatch.setenv("DAW_AGENT12",str(int(agent)))
    q=Question(question="Em chỉ có MIDI, đánh giá chất lượng vocal giúp em",guided=True,daw="FL Studio")
    answer=coach(q,root=root)
    assert answer.scope=="missing" and not answer.sources and not answer.trace12
    assert not answer.observations and "bản thu" in answer.summary
