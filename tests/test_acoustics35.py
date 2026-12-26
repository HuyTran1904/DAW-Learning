from pathlib import Path

import pytest

from coach import knowledge as kb
from coach.review import can_embed


@pytest.mark.parametrize("query,expected",[
    ("Sóng dừng trên dây đàn xuất hiện thế nào?", "unsw-wave"),
    ("Vì sao bồi âm dây đàn lệch số nguyên?","unsw-stiff"),
    ("CombN trong SuperCollider, decaytime để làm gì?", "sc-comb"),
    ("Pan2 giữ công suất khi đặt ở giữa ra sao?", "sc-pan"),
    ("Csound port làm mượt tín hiệu điều khiển thế nào?", "cs-port"),
])
def test_independent_reference_and_original_exercise(query:str,expected:str,tmp_path:Path) -> None:
    _,rows=kb.search(query,tmp_path)
    assert rows and rows[0]["id"]==expected
    row=rows[0]
    assert len(row["checksum"])==64 and row["locator"] and row["review"]
    assert all(row.get(k) for k in ("technical","beginner","objective","prerequisites","related_skills"))
    assert row["beginner"] not in row["note"] and row["technical"] not in row["note"]
    assert row["exercise"]["condition"] not in row["note"]
    assert not can_embed(row)
    assert not row["rights"]["training"] and not row["rights"]["store_original"]
    assert row["exercise"]["check"] and row["exercise"]["exception"]


def test_technical_vocabulary_does_not_match_unrelated_requests(tmp_path:Path) -> None:
    for q in ("Giải phương trình số nguyên", "Tính đạo hàm hàm số nguyên"):
        assert not kb.search(q,tmp_path)[1]
    for q in ("Pan2 trong FL Studio", "CombN của Ableton", "ihtim trong Web Audio"):
        assert not any(r["id"].startswith(("cs-","sc-")) for r in kb.search(q,tmp_path)[1])


@pytest.mark.parametrize("q",["Hướng dẫn đọc bản đồ thành phố", "Hướng dẫn nấu phở cho gia đình","huong dan tra cuu ma thanh pho"])
def test_instruction_word_is_not_an_instrument(q:str,tmp_path:Path) -> None:
    assert not kb.search(q,tmp_path)[1]


@pytest.mark.parametrize("failures,expected",[(1,2),(10,5)])
def test_atomic_replace_transient_windows_denial(tmp_path:Path,monkeypatch:pytest.MonkeyPatch,failures:int,expected:int) -> None:
    from coach import collect
    target=tmp_path/"report.json"
    target.write_text("old",encoding="utf8")
    original=Path.replace
    calls=[]
    def locked(path:Path,dest:Path) -> Path:
        calls.append(path)
        assert target.read_text("utf8")=="old"
        if len(calls)<=failures:
            error=PermissionError("busy")
            error.winerror=5
            raise error
        return original(path,dest)
    monkeypatch.setattr(Path,"replace",locked)
    monkeypatch.setattr(collect.time,"sleep",lambda _:None)
    if failures==1:
        collect.save(target,"new")
        assert target.read_text("utf8")=='"new"'
    else:
        with pytest.raises(PermissionError):
            collect.save(target,"new")
        assert target.read_text("utf8")=="old"
    assert len(calls)==expected and list(tmp_path.iterdir())==[target]


@pytest.mark.parametrize("q",["Cách gảy một dây đàn","Trên dây đàn nên chơi hợp âm nào","Nốt cao nhất của dây đàn guitar"])
def test_guitar_performance_is_not_an_acoustics_request(q:str,tmp_path:Path) -> None:
    assert not any(r["id"].startswith("unsw-") for r in kb.search(q,tmp_path)[1])
