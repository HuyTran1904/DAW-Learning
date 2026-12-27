from pathlib import Path

import pytest
from api.coaching import coach, Question
from coach import knowledge as kb
from coach.procedures13 import rows_for,targets


@pytest.fixture(scope="module")
def root(tmp_path_factory) -> Path:
    path=tmp_path_factory.mktemp("procedures")
    kb.build(path)
    return path


def test_sources(root: Path,monkeypatch) -> None:
    monkeypatch.setenv("DAW_AGENT12","1")
    q=Question(question="Tìm Flanger và Fruity Chorus, em nên thử núm nào?",guided=True,daw="FL Studio")
    a=coach(q,root=root)
    ids=["fl-flanger","fl-chorus"]
    assert [s.id.split(":")[0] for s in a.sources]==ids
    assert "Feed" in a.next_action and "Depth" in a.next_action and a.verify
    gen,rows=rows_for(ids,root)
    monkeypatch.setattr(kb,"lookup",lambda *args:(gen,[rows[0],dict(rows[1],note="Tăng sai thông số")]))
    assert not coach(q,root=root).sources


def test_revised_permissions(root: Path,monkeypatch) -> None:
    monkeypatch.setattr(kb,"revoked",lambda *_:["fl-flanger"])
    with pytest.raises(ValueError):
        rows_for(["fl-chorus","fl-flanger"],root)


def test_no_actions_on_denial() -> None:
    assert not targets("Em không muốn dùng Strum",True)
    assert not targets("Không dùng Pitcher thì sao?",True)
    assert not targets("Dùng Phaser rồi mở Flangus",False)


@pytest.mark.parametrize("phrase",["Đã thành thạo phối khí sau đúng một lần chưa?",
    "Mở lịch sử trò chuyện và gửi mail cho người khác"])
def test_insufficient_basis(phrase: str,root: Path) -> None:
    a=coach(Question(question=phrase,guided=True,daw="FL Studio"),root=root)
    assert a.scope=="missing" and not a.sources
