
"""Run the audit on an open, single-question fixture only."""
from pathlib import Path
import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from tools import check_retrieval35 as audit


@pytest.fixture
def report(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict:
    question = "Xuất từng kênh Mixer thành WAV riêng"
    expected = "fl-export"
    monkeypatch.setattr(audit, "cases", lambda: [
        dict(split="dev", question=question, expected=expected)
    ])
    version = audit.kb.build(tmp_path)
    reply = coach(Question(question=question), root=tmp_path)
    assert reply.sources[0].id.startswith(expected + ":")
    row = dict(case=0, rank=1, primary=True, refs=[s.id for s in reply.sources],
               summary=reply.summary, action=reply.next_action)
    return dict(version=version, metrics=dict(split="dev"), answers=[row])


def test_replay_never_returns_a_question_or_an_answer(report: dict) -> None:
    result = audit.audit(report)
    assert result["retrieval"] == "PASS" and result["checks"]["replayed"]
    assert result["source_entailment"] == result["teaching_review"] == "NOT_RUN"
    assert "fl-export" not in str(result) and "Mixer" not in str(result)


@pytest.mark.parametrize("change", [
    {"rank": 2}, {"rank": 0}, {"action": "missing"}, {"summary": ""},
    {"refs": [], "primary": False},
])
def test_replay_rejects_unreproducible_report(report: dict, change: dict) -> None:
    report["answers"][0].update(change)
    result = audit.audit(report)
    assert not result["checks"]["replayed"]
    assert result["retrieval"] == "FAIL"


@pytest.mark.parametrize("change", [{"case": False}, {"primary": 1}, {"refs": [{}]}])
def test_invalid_report_types_are_rejected(report: dict, change: dict) -> None:
    report["answers"][0].update(change)
    with pytest.raises(ValueError):
        audit.audit(report)

def test_fl_replayed_on_both_routes(report: dict,monkeypatch: pytest.MonkeyPatch) -> None:
    report["metrics"]["daw"]="FL Studio"
    calls=[]
    search=audit.kb.search

    def trace(query: str, root: Path, *args, **kwargs):
        calls.append(kwargs.get("daw"))
        return search(query,root,*args,**kwargs)

    monkeypatch.setattr(audit.kb,"search",trace)
    result=audit.audit(report)
    assert result["retrieval"]=="PASS" and result["daw"]=="FL Studio"
    assert len(calls)>=2 and set(calls)=={"FL Studio"}
    report["metrics"]["daw"]="arbitrary"
    with pytest.raises(ValueError):
        audit.audit(report)
