from pathlib import Path
import csv
import pytest

from tools.panel57 import issue, count, validate


def test_unfilled_ballots_are_not_approval(tmp_path: Path) -> None:
    manifest=[{"key":"lesson","digest":"a"*64,"group":"workshop"}]
    issue(tmp_path,manifest)
    assert count(tmp_path,manifest)["status"]=="NOT_RUN"
    with pytest.raises(FileExistsError):
        issue(tmp_path,manifest)
    with pytest.raises(ValueError):
        count(tmp_path,[dict(manifest[0],digest="b"*64)])
    path=tmp_path/"review.csv"
    rows=list(csv.DictReader(path.read_text("utf-8-sig").splitlines()))
    assert not rows[0]["reviewer"] and not rows[0]["outcome"]
    with pytest.raises(ValueError):
        validate([*rows,*rows],manifest)
    with pytest.raises(ValueError):
        validate([dict(rows[0],outcome="pass")],manifest)
    with pytest.raises(ValueError):
        validate([dict(rows[0],reviewer="Codex",outcome="pass")],manifest)
    with pytest.raises(ValueError):
        validate([],manifest)

def test_review_stays_attached_to_rendered_lesson(tmp_path: Path) -> None:
    from tools.panel57 import booklet, check_booklet

    entries=[({"key":"Q01","group":"fl","digest":"a"*64},["<test>","A & B"])]
    content=booklet(entries)
    assert "&lt;test&gt;" in content and "A &amp; B" in content
    path=tmp_path/"lessons.html"
    path.write_bytes(content.encode("utf8"))
    check_booklet(tmp_path,entries)
    path.write_bytes(content.replace("A &amp; B","C").encode("utf8"))
    with pytest.raises(ValueError):
        check_booklet(tmp_path,entries)


def test_serious_issue_cannot_be_approved_or_grant_training() -> None:
    from datetime import date
    manifest=[{"key":"Q01","group":"fl","digest":"b"*64}]
    row=dict(manifest[0],reviewer="test-review",date=date.today().isoformat(),source="yes",
             correct="yes",repeatable="yes",understandable="yes",serious_error="yes",
             outcome="pass",note="unit test only")
    with pytest.raises(ValueError):
        validate([row],manifest)
    row.update(outcome="revise",correct="no")
    result=validate([row],manifest)
    assert result["serious_flags"]==1 and result["submitted"]=={"fl":1}
    assert result["status"]=="REVIEW_REQUIRED" and not result["training_permission"]
    row.update(outcome="pass",serious_error="no",correct="yes")
    assert validate([row],manifest)["status"]=="REVIEW_REQUIRED"
