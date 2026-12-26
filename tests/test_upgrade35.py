from pathlib import Path

import pytest

from coach import knowledge as kb


def test_launch_updates_previous_generation_without_overriding_rollback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    all_rows=kb.catalog()
    older=[r for r in all_rows if not r["id"].startswith("lm-")]
    monkeypatch.setattr(kb,"catalog",lambda:older)
    previous=kb.build(tmp_path)
    monkeypatch.setattr(kb,"catalog",lambda:all_rows)
    current=kb.prepare(tmp_path)
    assert current!=previous and kb.search("ngũ cung",tmp_path)[1][0]["id"]=="lm-pentatonic"
    assert kb.rollback(tmp_path)==previous
    assert kb.prepare(tmp_path)==previous
    assert kb.build(tmp_path)==current
    assert kb.prepare(tmp_path)==current


def test_launch_preserves_revoked_and_does_not_silently_restore_corrupt_index(tmp_path: Path) -> None:
    initial=kb.prepare(tmp_path)
    without=kb.remove("lm-pentatonic",tmp_path)
    assert kb.prepare(tmp_path)==without
    assert kb.rollback(tmp_path)==initial
    assert kb.prepare(tmp_path)==initial
    assert not any(r["id"]=="lm-pentatonic" for r in kb.search("ngũ cung",tmp_path)[1])
    kb.verify(tmp_path,initial).write_bytes(b"bad index")
    with pytest.raises(ValueError):
        kb.prepare(tmp_path)
    assert kb.active(tmp_path)==initial
