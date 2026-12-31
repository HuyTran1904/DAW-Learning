from pathlib import Path
from uuid import uuid4
import pytest

from api.backups import backup,recover
from api.classroom import Conflict,migrate
from api.foundation_piece import PieceBar,PieceData,PieceWrite,pieces
from api.song38 import Notebook


def test_resubmit_and_backup(tmp_path:Path)->None:
    path=tmp_path/"work.db"
    migrate(path)
    book=Notebook(profile="a",project="song")
    bar=PieceBar(kick=1,clap=2,bass=[1,0,0,0],harmony=1,melody=[0,1,3,5])
    data=PieceData(bars=[bar]*16,tonic=0,minor=False,bpm=96,cursor=8,support="blank",
                   rationale="",repair="",change_bar=9,compared=False,fl=False,checked=False,wave=None,matches=False)
    write=PieceWrite(**book.model_dump(),data=data,operation=str(uuid4()),submitted=False,revision=0)
    assert len(pieces(path,write))==len(pieces(path,write))==1
    write.operation=str(uuid4())
    with pytest.raises(Conflict):
        pieces(path,write)
    write.revision=1
    write.submitted=True
    first=pieces(path,write)[-1]
    assert not first.evidence[0].observed
    data.bars[8]=bar.model_copy(update={"harmony":4})
    data.compared=True
    data.rationale="Giữ nốt chung"
    data.repair="Đổi hợp âm ở đầu phần hai"
    write.revision=2
    write.operation=str(uuid4())
    history=pieces(path,write)
    assert all(x.observed for x in history[-1].evidence[:-1])
    assert not history[-1].evidence[-1].observed
    assert history[1]==first
    assert not pieces(path,book.model_copy(update={"profile":"b"}))
    blob=backup(path)
    copy=recover(tmp_path,blob,recover(tmp_path,blob,"").digest)
    assert pieces(tmp_path/f"recovered-{copy.identifier}.sqlite3",book)==history
