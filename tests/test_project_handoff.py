from pathlib import Path

import pytest
from fastapi import HTTPException

from api import backups
from api.classroom import migrate
from api.projects16 import project
from tests.test_evidence17 import AB, C, KEY, record

READY = dict(material="Tự thu", vocal="mix", instrumental="tập", vocalTest="Mở được",
             instrumentalTest="Mở được", credit="tự thu", source="tự thu", stemPlan="Không hẹn")


def test_delivery_and_archive(tmp_path: Path) -> None:
    db = tmp_path/"local.db"
    migrate(db)
    base = AB | dict(refAB="1")
    project(db, record(0, base))
    trial = base | C | READY | dict(refC="2")
    project(db, record(1, trial, 3))
    final = trial | dict(finalSlot="B", finalRevision="1", finalDigest="b"*64, refPack="3")
    for change in (dict(finalRevision="9"),dict(finalDigest="a"*64),dict(stemPlan="Có hẹn"),
                   dict(finalSlot="A",finalDigest="a"*64),dict(credit="")):
        with pytest.raises(HTTPException):
            project(db,record(2,final | change,3))
    project(db,record(2,final,3))
    project(db,record(3,final|dict(why="Tôi muốn giữ độ rộng"),3))
    for change in (dict(instrumentalFile="e"*64),dict(stemPlan="Có hẹn",stems="a",stemTest="Mở được")):
        with pytest.raises(HTTPException):
            project(db,record(4,final|change,3))
    raw = backups.backup(db)
    copy = backups.recover(tmp_path, raw, backups.recover(tmp_path, raw, "").digest)
    assert project(tmp_path/f"recovered-{copy.identifier}.sqlite3", KEY) == project(db,KEY)


def test_legacy_c_restore_and_append(tmp_path: Path) -> None:
    db = tmp_path/"local.db"
    migrate(db)
    base = AB | dict(refAB="1")
    project(db, record(0, base))
    legacy = base | C | READY | dict(refC="2", refPack="2", after="Giữ bản C")
    project(db,record(1,legacy,3))
    raw=backups.backup(db)
    copy=backups.recover(tmp_path,raw,backups.recover(tmp_path,raw,"").digest)
    restored=tmp_path/f"recovered-{copy.identifier}.sqlite3"
    assert project(restored,KEY)==project(db,KEY)
    project(restored,record(2,legacy|dict(why="tự kiểm"),3))
    assert len(project(db,KEY).versions)==2
