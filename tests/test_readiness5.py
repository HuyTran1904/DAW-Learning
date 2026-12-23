import json
from pathlib import Path
import pytest
from tools import train5,corpus53


def test_price_is_never_an_authorization() -> None:
    assert train5.estimate({})["total_vnd"] is None
    values={k:0 for k in train5.FIELDS}
    values.update(usd_hour=1,vnd_usd=20000,setup=30,train=60,storage_vnd=5000,source="test",date="test")
    result=train5.readiness(dict.fromkeys(("3090","4090"),values))
    assert result["estimates"]["4090"]==dict(total_vnd=42000,max_training_hours=3.41)
    assert result["authorized_vnd"]==0 and result["decision"]=="DO_NOT_RENT"
    for value in (False,-1,float("nan")):
        with pytest.raises(ValueError):
            train5.estimate(dict(values,train=value))


def test_review_is_not_training(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    for mod in (train5,corpus53):
        monkeypatch.setattr(mod,"ROOT",tmp_path)
    review=tmp_path/"review"
    corpus53.build(review,tmp_path/"kb")
    assert train5.audit(review)["eligible"]==0
    with pytest.raises(ValueError):
        train5.audit(tmp_path/"held")
    m=review/"manifest.json"
    manifest=json.loads(m.read_text("utf8"))
    manifest["eligible"]=999
    m.write_text(json.dumps(manifest),encoding="utf8")
    assert train5.audit(review)["exported"]==0
    (review/"queue.json").write_text("[]",encoding="utf8")
    with pytest.raises(ValueError):
        train5.audit(review)
