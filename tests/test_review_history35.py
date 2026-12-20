import pytest

pytest.importorskip("fastapi")
from api.review import Submission, review
from test_music35 import smf
from test_mix_coach import wav


def beat(offset: int, count: int=4) -> bytes:
    return smf([(480*i+offset+dt,action,36,0) for i in range(count)
                for dt,action in [(0,"on"),(40,"off")]])


def test_target_is_independent_of_performance_but_respects_swing_and_pocket() -> None:
    a=review(Submission(kind="groove"),beat(24)).metric
    b=review(Submission(kind="groove"),beat(12)).metric
    c=review(Submission(kind="groove",delay=25.),beat(24)).metric
    assert a and b and c
    assert (a.value,b.value,c.value)==pytest.approx((25,12.5,0))
    assert a.target==b.target and a.target!=c.target
    assert a.target!=review(Submission(kind="groove",swing=.6),beat(24)).metric.target
    assert a.target!=review(Submission(kind="groove"),beat(24,3)).metric.target
    assert a.used==a.total==4
    assert set(a.model_dump())=={"kind","target","setup","value","used","total","extra"}


def test_reference_comparison_tracks_only_paired_notes() -> None:
    q=Submission(kind="reference",aligned=True)
    a=review(q,beat(24,3),beat(0)).metric
    b=review(q,beat(0,5),beat(0)).metric
    assert a and b
    assert a.used==3 and a.total==4 and a.value==pytest.approx(25)
    assert a.target==b.target and b.extra==1
    assert a.target!=review(q,beat(24),beat(12)).metric.target
    assert review(q,beat(200),beat(0)).metric is None


def test_pitch_retains_unknown_without_fabricating_zero() -> None:
    q=Submission(kind="melody",aligned=True)
    tiny=smf([(0,"on",57,0),(20,"off",57,0)])
    assert review(q,wav("single"),tiny).metric is None
    target=smf([(0,"on",57,0),(1920,"off",57,0)])
    a=review(q,wav("single"),target).metric
    assert a and a.used==a.total==1 and a.value<10


@pytest.mark.parametrize("kind",["lowend","vocal","arrangement"])
def test_local_audio_metrics_have_region_and_no_media(kind: str) -> None:
    q=Submission(kind=kind,aligned=True,length=2)
    a=review(q,wav("fixed"),wav("fixed") if kind!="arrangement" else b"").metric
    b=review(q.model_copy(update={"origin":1.}),wav("fixed"),wav("fixed") if kind!="arrangement" else b"").metric
    assert a and b and a.target!=b.target
    assert a.value==pytest.approx(0 if kind=="arrangement" else 2)
    assert len(a.model_dump_json())<320


def test_voicing_uses_simultaneous_span() -> None:
    raw=smf([(0,"on",60,0),(0,"on",67,0),(480,"off",60,0),(480,"off",67,0)])
    a=review(Submission(kind="voicing"),raw).metric
    assert a and a.value==7 and a.total==1
    assert review(Submission(kind="voicing"),beat(0)).metric is None
