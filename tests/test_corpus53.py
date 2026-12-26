from datetime import date
import json
from pathlib import Path

import pytest

from tools import corpus53 as corpus
from coach import knowledge as kb


def test_import_and_withdrawal(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(corpus,"ROOT",tmp_path)
    index=tmp_path/"kb"
    folder=tmp_path/"review"
    run=corpus.build(folder,index)
    rows=json.loads((folder/"queue.json").read_text("utf8"))
    assert len(rows)==run["records"]==sum(run["outcomes"].values())
    assert len({r["key"] for r in rows})==len(rows)
    assert run["eligible"]==run["exported"]==run["used"]==0
    assert run["pending"]>0 and not any(run["split"].values())
    assert corpus.build(tmp_path/"second",index)==run
    with pytest.raises(FileExistsError):
        corpus.build(folder,index)
    item=next(r for r in rows if r["state"]=="quarantine" and r["source"]=="fl-playlist")
    assert "split" not in item["candidate"] and "approved_answer" not in item["candidate"]
    assert not item["candidate"]["approved"]
    record=corpus.Decision(item=item["key"],digest=item["digest"],role="owner",
                reviewer="test-only",verdict="revoke",reason="test only",day=date.today(),
                version=corpus.VERSION)
    with pytest.raises(ValueError):
        corpus.decide(folder,record.model_copy(update={"digest":"invalid"}))
    corpus.decide(folder,record)
    assert item["source"] in kb.revoked(index)
    with pytest.raises(ValueError):
        corpus.decide(folder,record)
    assert not kb.recall(item["key"],index)[1]
    assert kb.rollback(index)==run["index"]
    assert not kb.recall(item["key"],index)[1]
    assert corpus.build(tmp_path/"updated",index)["outcomes"]["withdrawn"]>=1


def test_scope_and_private_rows(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        corpus.build(tmp_path/"review",Path("outside"))
    row=next(r for r in kb.catalog() if r["id"]=="fl-playlist")
    meta=corpus.inspect([row],set())
    with pytest.raises(ValueError):
        corpus.inspect([row,row],set())
    unsafe={**row,"exercise":{**row["exercise"],"question":"private.wav"}}
    assert corpus.queue([unsafe],meta)[0]["state"]=="privacy_check"
    assert corpus.queue([row,row],meta*2)[1]["state"]=="duplicate"
