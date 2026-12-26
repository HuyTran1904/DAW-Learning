from datetime import date
import json
from pathlib import Path
import pytest
from tools import package63
from tools.cost63 import scenario


@pytest.mark.parametrize("card",["3090","4090"])
def test_card_uses_only_supplied_throughput_and_includes_fees(card: str) -> None:
    data=dict(usd_hour=1,vnd_usd=25000,tokens_per_second=100,source="test",date=date.today().isoformat(),
              setup=10,download=20,evaluation=10,save=10,upload=10,storage_vnd=2500,
              payment_vnd=1000,transfer_vnd=1500,disk_gib=50,speed_source="hypothesis")
    actual=scenario(card,data,360000,2,90000)
    assert actual["training_hours"]==2 and actual["total_vnd"]==96000 and actual["short_vnd"]==6000
    assert not actual["spend_authorized"] and 0<actual["pilot_tokens"]<360000
    assert scenario(card,{},360000,2,100000)["total_vnd"] is None
    assert scenario(card,data,None,2,100000)["total_vnd"] is None
    for invalid in (True,0,-1,float("nan")):
        with pytest.raises(ValueError):
            scenario(card,dict(data,tokens_per_second=invalid),12,1,123)


def test_only_clean_fixture_bundle_is_accepted(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    for name in package63.FILES:
        (tmp_path/name).parent.mkdir(exist_ok=True,parents=True)
        (tmp_path/name).write_bytes(Path(name).read_bytes())
    monkeypatch.chdir(tmp_path)
    root=Path("runs5/with spaces/fixture bundle")
    result=package63.build(root)
    assert not result["transfer"] and not result["weights"] and not result["data"]
    for name in [".env","student.wav","test.jsonl","private.sqlite3"]:
        extra=root/name
        extra.touch()
        with pytest.raises(ValueError):
            package63.verify(root)
        extra.unlink()
    meta=root/"manifest.json"
    meta.write_text(json.dumps(dict(result,transfer=True)))
    with pytest.raises(ValueError):
        package63.verify(root)
    meta.write_text(json.dumps(result))
    (root/package63.FILES[0]).write_bytes(b"wrong checksum")
    with pytest.raises(ValueError):
        package63.verify(root)

def test_cross_platform_loss_tolerance_is_bounded() -> None:
    same=package63.equivalent_scores
    assert same([1.,2.],[1.,2.0000003],True)
    assert not same([1.,2.],[1.,2.0000003],False)
    assert not same([1.,2.],[1.,2.001],True)
    assert not same([],[],True)
    assert not same([1.,float("inf")],[1.,float("inf")],True)
