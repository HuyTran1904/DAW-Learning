from pathlib import Path
import pytest

from coach import knowledge as kb
from tools.coach_kb import evaluate


def test_generations(tmp_path: Path,monkeypatch) -> None:
    first=kb.build(tmp_path)
    assert kb.build(tmp_path)==first
    assert kb.search("midi input keyboard",tmp_path)[1][0]["id"]=="fl-midi"
    second=kb.remove("fl-midi",tmp_path)
    assert second!=first and kb.rollback(tmp_path)==first
    assert all(r["id"]!="fl-midi" for r in kb.search("midi input keyboard",tmp_path)[1])
    kb.verify(tmp_path,second).write_bytes(b"invalid")
    with pytest.raises(ValueError):
        kb.rollback(tmp_path)
    assert kb.active(tmp_path)==first
    monkeypatch.setattr(kb,"catalog",lambda:[])
    with pytest.raises(ValueError):
        kb.build(tmp_path)
    assert not kb.search("piano",tmp_path)[1]


def test_permissions() -> None:
    row=kb.catalog()[-1]
    assert kb.permitted(row)
    for change in [dict(expires="2001-01-01"),dict(rights={}),dict(status="pending")]:
        assert not kb.permitted({**row,**change})
    assert {"-6db","2.5khz","150ms"}<=kb.terms("−6 dB, 2,5 kHz, 150 ms")


def test_legacy(tmp_path: Path) -> None:
    new=evaluate("legacy",tmp_path)["new"]
    assert (new["top1"],new["empty"])==(24,4)


def test_partial_build_and_failure(tmp_path: Path,monkeypatch) -> None:
    original=kb.build(tmp_path)
    rows=kb.catalog()
    changed=[*rows[:-1],{**rows[-1],"note":"Updated note for the incremental build fixture"}]
    monkeypatch.setattr(kb,"catalog",lambda:changed)
    def interrupt(text: str) -> set[str]:
        raise RuntimeError("interrupted")
    real=kb.terms
    monkeypatch.setattr(kb,"terms",interrupt)
    with pytest.raises(RuntimeError):
        kb.build(tmp_path)
    assert kb.active(tmp_path)==original
    calls=[]
    def count(text: str) -> set[str]:
        calls.append(text)
        return real(text)
    monkeypatch.setattr(kb,"terms",count)
    assert kb.build(tmp_path)!=original and len(calls)==1
    assert kb.rollback(tmp_path)==original


def test_stale_payload_is_denied_before_and_after_ranking(tmp_path: Path, monkeypatch) -> None:
    kb.build(tmp_path)
    rows=kb.catalog()
    original=next(r for r in rows if r["id"]=="fl-chopper")
    assert kb.search("Time Multiplier trong Chopper",tmp_path)[1][0]["id"]==original["id"]
    for patch in [{"note":"Revised lesson"}, {"rights":{}}, {"expires":"2000-01-01"},
                  {"exercise":dict(original["exercise"],check="Revised check")}]:
        updated=[{**r,**patch} if r is original else r for r in rows]
        monkeypatch.setattr(kb,"catalog",lambda:updated)
        assert not kb.lookup((original["id"],),tmp_path)[1]
        assert all(r["id"]!=original["id"] for r in kb.search("Chopper",tmp_path)[1])


def test_lookup_keeps_all_requested_sections_in_order(tmp_path: Path) -> None:
    rows=kb.catalog()
    ids=("fl-arp","mt-meter","fl-mixer","fl-playlist")
    found=kb.lookup(ids,tmp_path)[1]
    expected=[r for sid in ids for r in rows if r["id"]==sid]
    assert found==expected
    assert kb.lookup((),tmp_path)[1]==[]
    assert kb.lookup(("missing-source",),tmp_path)[1]==[]
