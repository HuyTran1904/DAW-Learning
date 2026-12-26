from pathlib import Path

import pytest
from tools import editor57
from tools.batch57 import assign, clean_example, project


def test_new_music_sessions_are_grounded_and_stay_in_quarantine() -> None:
    items=editor57.examples()
    assert len(items)==len({i.lesson for i in items})==len({i.request for i in items})==80
    assert sum(i.task=="review" for i in items)==40
    assert sum(bool(i.prior) for i in items)==40
    assert all(clean_example(i) and not i.approved for i in items)
    for item in items:
        messages=project(item)["messages"]
        assert messages[-1]["content"]==item.proposed_answer
        assert item.recheck in item.proposed_answer and item.limit in item.proposed_answer
        if item.task=="review":
            assert item.readings and not item.prior
            assert "measurements" in messages[-2]["content"]
        else:
            assert len(messages)==5 and not item.readings
    assert not assign([i.model_dump() for i in items])


def test_wrong_measured_value_blocks_the_batch() -> None:
    line=editor57.lines("measure")[0]
    line[7]="999999"
    with pytest.raises(ValueError,match="measurement mismatch"):
        editor57.measured(line,0)


def test_incoming_stays_private_and_cannot_replace_a_review(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        editor57.publish(tmp_path)
