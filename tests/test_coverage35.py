from copy import deepcopy

import pytest

from coach import knowledge
from tools.coverage35 import coverage


def test_assignment_is_exclusive_and_unreviewed_items_stay_visible() -> None:
    rows=knowledge.catalog()
    report=coverage(rows)
    assert len(report["groups"])==11 and sum(g["target"] for g in report["groups"])==500
    assert report["eligible"]==sum(g["count"] for g in report["groups"])+len(report["other"])+len(report["unassigned"])
    assert not report["unassigned"]
    assert all(g["remaining"]==max(0,g["target"]-g["count"]) for g in report["groups"])
    assert sum(len(g["items"]) for g in report["groups"])==len({k for g in report["groups"] for k in g["items"]})
    row=deepcopy(next(r for r in rows if r.get("exercise")))
    row["id"]="new-topic"
    assert len(coverage([row])["unassigned"])==1
    row["exercise"]["check"]=""
    assert coverage([row])["eligible"]==0


def test_deleting_sources_reduces_actual_coverage_and_duplicates_fail() -> None:
    rows=knowledge.catalog()
    row=next(r for r in rows if r["id"]=="sc-pan")
    assert coverage([row])["counted"]==1
    assert coverage([])["remaining"]==500
    with pytest.raises(ValueError):
        coverage([row,row])
    assert coverage([dict(row,status="pending")])["counted"]==0


@pytest.mark.parametrize("field", ["evidence","genres","related_skills","prerequisites","level","language","skill","checksum"])
def test_incomplete_lessons_do_not_count_towards_roadmap(field: str) -> None:
    from coach.review import audit
    lesson = dict(next(r for r in knowledge.catalog() if r["id"]=="mt-meter"))
    lesson.pop(field)
    assert coverage([lesson])["eligible"] == audit([lesson])["teaching_fields"] == 0


def test_audit_and_roadmap_measure_the_same_eligible_pool() -> None:
    from coach.review import audit
    rows=knowledge.catalog()
    assert coverage(rows)["eligible"]==audit(rows)["teaching_fields"]


def test_publisher_evidence_counts_curriculum_separately_and_excludes_unknown_hosts() -> None:
    rows = knowledge.catalog()
    pubs = coverage(rows)["publishers"]
    assert not pubs["unverified"]
    assert sum(pubs["curriculum"].values()) == coverage(rows)["counted"]
    assert sum(pubs["supplementary"].values()) == len(coverage(rows)["other"])
    assert "NumPy" in pubs["supplementary"] and "NumPy" not in pubs["curriculum"]
    assert pubs["curriculum"]["Ableton"] > 1
    one = next(r for r in rows if r["id"] == "mt-meter")
    for changed in (dict(one, url="https://unverified.example.org/"),
                    dict(one, publisher="Another publisher")):
        report = coverage([changed])["publishers"]
        assert not report["curriculum"] and len(report["unverified"]) == 1
    assert coverage([])["publishers"]["curriculum"] == {}
