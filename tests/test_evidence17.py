from pathlib import Path

import pytest
from fastapi import HTTPException
from api import backups
from api.classroom import migrate
from api.projects16 import ProjectKey, project
from tests.test_projects16 import write

KEY = ProjectKey(profile="local", project="demo", kind="brief")
AB = dict(take="Giữ B", wins="Rõ", cost="Mỏng", region="1:04", level="Đã cân mức")
C = dict(versionC="mix", changeC="Giảm", changed="0:23", control="0:42",
         resultC="Gần", side="Khô", after="Quay lại B", why="Giữ chiều sâu")
WAV = [dict(slot=s, digest=s.lower()*64, seconds=65, peak=.2, rate=44100) for s in "ABC"]


def record(revision: int, values: dict[str, str], count: int = 2):
    return write(KEY, revision, answers=[dict(key=k, value=v) for k,v in values.items()], waves=WAV[:count])


def test_u02_u04_reject_false_links_and_review_transfer(tmp_path: Path) -> None:
    path = tmp_path / "local.db"
    migrate(path)
    for bad in (dict(refAB="2"), dict(refAB="1", region="1:05"), dict(refAB="1",region="0:60")):
        with pytest.raises(HTTPException) as exc:
            project(path, record(0, AB | bad))
        assert exc.value.status_code == 422
    saved = AB | dict(refAB="1")
    project(path, record(0, saved))
    sheet = saved | dict(r1_target="1", r1_ab="Chọn A")
    project(path, record(1, sheet))
    for bad in (dict(r1_target="2"), dict(take="Giữ A"),dict(refC="3",control="00:23"),
                dict(refC="3",control="1:05"),dict(refC="3",control="9:59")):
        with pytest.raises(HTTPException):
            project(path, record(2, sheet | C | bad,3))


def test_u07_old_and_linked_versions_restore(tmp_path: Path) -> None:
    path = tmp_path / "local.db"
    migrate(path)
    project(path, record(0, AB,0))
    saved = AB | dict(refAB="2")
    project(path, record(1, saved))
    data = saved | C | dict(refC="3",r1_target="2",r1_ab="Chọn B")
    project(path, record(2, data,3))
    project(path, record(3, data | dict(why="Giữ độ sâu"),3))
    raw = backups.backup(path)
    copy = backups.recover(tmp_path,raw,backups.recover(tmp_path,raw,"").digest)
    restored = tmp_path / f"recovered-{copy.identifier}.sqlite3"
    assert project(restored,KEY) == project(path,KEY)
    project(restored, record(4,data,3))
    assert len(project(path,KEY).versions) == 4


def test_u07_archive_checks_references(tmp_path: Path) -> None:
    from contextlib import closing
    import sqlite3

    path = tmp_path / "local.db"
    migrate(path)
    project(path,record(0,AB))
    bad = record(1,AB | dict(refAB="1"))
    with closing(sqlite3.connect(tmp_path/"local.db.songs.sqlite3")) as db, db:
        db.execute("UPDATE project_v16 SET data=?", (record(0,AB|dict(refAB="9")).data.model_dump_json(),))
    with pytest.raises(ValueError):
        backups.backup(path)
    with pytest.raises(ValueError):
        project(path,bad)



def test_old_unlinked_sheet_replacement_is_readable_but_new_writes_must_clear(tmp_path: Path) -> None:
    from contextlib import closing
    import sqlite3

    path = tmp_path / "local.db"
    migrate(path)
    project(path, record(0, AB, 0))
    project(path, record(1, AB | dict(r1_target="1", r1_ab="Chọn B"), 0))
    retarget = record(2, AB | dict(r1_target="2", r1_ab="Chọn A"), 0)
    with pytest.raises(HTTPException):
        project(path, retarget)
    project(path, record(2, AB, 0))
    # Pre-upgrade rows could start a separate sheet without an intermediate save.
    with closing(sqlite3.connect(tmp_path / "local.db.songs.sqlite3")) as db, db:
        db.execute("UPDATE project_v16 SET data=? WHERE revision=3", (retarget.data.model_dump_json(),))
    log = project(path, KEY)
    assert log.versions[-1].data == retarget.data
    assert not log.versions[-1].data.waves
    assert backups.recover(tmp_path, backups.backup(path), "").notebook


def test_pack_reference_cannot_outlive_original_c(tmp_path: Path) -> None:
    path = tmp_path / "local.db"
    migrate(path)
    project(path, record(0, AB | dict(refAB="1")))
    content = AB | C | dict(refAB="1",refC="2",after="Giữ bản C",vocalTest="Mở được",
                             instrumentalTest="Mở được",refPack="2")
    project(path,record(1,content,3))
    for patch in (dict(refC="3"),dict(lengthC="7"),dict(vocalFile="b"*64,instrumentalFile="b"*64)):
        with pytest.raises(HTTPException):
            project(path,record(2,content | patch,3))

