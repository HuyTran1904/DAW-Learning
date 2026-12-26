"""The listening instruction and the verification stay separate on delivery lessons."""
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach.knowledge import catalog


def test_mastering_action_does_not_repeat_the_check(tmp_path: Path) -> None:
    rows = [r for r in catalog() if r["id"].startswith("aud-master-")]
    assert len(rows) == 8
    for row in rows:
        result = coach(Question(question=row["exercise"]["question"]), root=tmp_path)
        assert result.topic == "ref-" + row["id"]
        assert row["exercise"]["condition"] in result.next_action
        assert row["exercise"]["check"] not in result.next_action
        assert row["exercise"]["check"] in result.verify
        assert not result.observations and not result.clips
