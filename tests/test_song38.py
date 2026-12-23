from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
from uuid import UUID

from fastapi import HTTPException
import pytest
from pydantic import ValidationError
from api.song38 import SongRead, SongWrite, revisions


def draft(n: int, op: int) -> SongWrite:
    return SongWrite.model_validate(dict(profile=" Huy ", project="Bài 1",revision=n,operation=str(UUID(int=op)),
        song=dict(version=1,style="rnb",seed="blank",vocal=False,key="Dm",section="Verse",bpm=88,
                  mood="ấm",cursor=n,readings=[],steps=[dict(mark="new",stale=False,note="") for _ in range(10)])))


def test_lost_reply_restore_and_isolate(tmp_path: Path) -> None:
    db = tmp_path/"library"
    db.write_bytes(b"untouched")
    read = SongRead(profile="huy",project="bài 1",revision=0)
    assert revisions(db,read) is None
    first = revisions(db,draft(0,1))
    assert first == revisions(db,draft(0,1)) == revisions(db,read)
    assert revisions(db,read.model_copy(update={"profile":"other"})) is None
    assert revisions(db,read.model_copy(update={"project":"other"})) is None
    second = revisions(db,draft(1,2))
    with pytest.raises(HTTPException) as err:
        revisions(db,draft(0,1))
    assert err.value.status_code == 409
    assert first and first == revisions(db,read.model_copy(update={"revision":1}))
    rollback = draft(2,3)
    rollback.song = first.song
    result = revisions(db,rollback)
    assert result and result.song == first.song and result.revision == 3
    assert revisions(db,read.model_copy(update={"revision":2})) == second
    assert db.read_bytes() == b"untouched"
    with sqlite3.connect(tmp_path/"library.songs.sqlite3") as con:
        assert con.execute("PRAGMA integrity_check").fetchone() == ("ok",)


def test_two_tabs(tmp_path: Path) -> None:
    def save(i: int) -> int:
        try:
            revisions(tmp_path/"library",draft(0,i))
            return 200
        except HTTPException as exc:
            return exc.status_code
    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(save,[1,2])) == [200,409]


@pytest.mark.parametrize("field",["version","bpm","steps","mastery","audio","key","skip"])
def test_invalid_payload(field: str) -> None:
    data=draft(0,1).model_dump()
    if field=="skip":
        data["song"]["steps"][0]["mark"]="skipped"
    else:
        data["song"][field]=" "
    with pytest.raises(ValidationError):
        SongWrite.model_validate(data)
