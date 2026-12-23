"""Unit cases for independent review accounting, never used for acceptance."""
from copy import deepcopy

import pytest

pytest.importorskip("fastapi")
from tools import review_dialogues35 as review


def sheets() -> tuple[list, dict, dict]:
    pack = [[{}, {}], [{}, {}]]
    empty = dict.fromkeys((*review.DIMENSIONS, "note"), "")
    left = dict(id=review.kb.digest(pack), answers=[empty.copy(), empty.copy()])
    return pack, left, deepcopy(left)


def test_missing_scores_never_count_as_agreement() -> None:
    pack, left, right = sheets()
    report = review.compare_sheets(pack, left, right)
    assert report["both_complete"] == 0
    assert report["both_rated"] == 0
    assert report["pending"] == 20
    assert report["decisive"] == 0
    assert report["agreement"] is None
    assert "PASS" not in str(report)


def test_disagreements_and_uncertainty_are_kept_separate() -> None:
    pack, left, right = sheets()
    left["answers"][0].update(music="pass", answer="change", genre="na", beginner="unsure",
                              action="change", note="private feedback")
    right["answers"][0].update(music="change", answer="change", genre="na", beginner="pass",
                               action="change")
    left["answers"][1]["citation"] = "pass"
    report = review.compare_sheets(pack, left, right)
    assert report["both_rated"] == 5 and report["pending"] == 15
    assert report["decisive"] == 3
    assert report["agreement"] == pytest.approx(.6667)
    assert report["items"]["music"]["disagree"] == 1
    assert report["items"]["answer"]["both_change"] == 1
    assert report["items"]["genre"]["not_applicable"] == 1
    assert report["items"]["beginner"]["uncertain"] == 1
    assert report["revisit"] == [1]
    assert "private feedback" not in str(report)


def test_only_sheets_for_the_same_pack_can_be_compared() -> None:
    pack, left, right = sheets()
    right["id"] = "other"
    with pytest.raises(ValueError, match="pack"):
        review.compare_sheets(pack, left, right)

def test_matching_marks_are_flagged_and_na_is_not_a_vote() -> None:
    pack, left, right = sheets()
    for sheet in (left, right):
        for row in sheet["answers"]:
            row.update(dict.fromkeys(review.DIMENSIONS, "na"))
    tied = review.compare_sheets(pack, left, right)
    assert tied["identical_marks"] and tied["agreement"] is None
    assert tied["both_complete"] == 2 and tied["pending"] == 0
    left["answers"][1]["music"] = "pass"
    result = review.compare_sheets(pack, left, right)
    assert not result["identical_marks"]
    assert result["items"]["music"]["applicability_dispute"] == 1
    assert result["agreement"] is None and result["revisit"] == [2]
