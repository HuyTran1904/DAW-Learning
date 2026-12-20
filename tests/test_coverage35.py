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
