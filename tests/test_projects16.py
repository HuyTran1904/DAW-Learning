from pathlib import Path
from uuid import UUID

import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from api import backups
from api.classroom import migrate
from api.projects16 import ProjectKey, ProjectWrite, project
from api.selfstudy import StudyLogWrite, history
from api.song38 import Notebook
from tests.study_fixtures import sample


def write(key: ProjectKey, parent: int = 0, **values: object) -> ProjectWrite:
    return ProjectWrite(**key.model_dump(), revision=parent, operation=str(UUID(int=parent+1)),
                        linked=False, data={"stage": 0, "pads": [1, 0, 1, 0],
                                             "answers": [], "waves": [], **values})


def test_two_profiles_tabs_and_lost_response(tmp_path: Path) -> None:
    path = tmp_path/"local.db"
    key = ProjectKey(profile=" HỌC ", project="Thử", kind="beat")
    assert not project(path, key).versions
    row = project(path, write(key))
    assert row == project(path, write(key))
    with pytest.raises(HTTPException) as error:
        project(path, write(key, pads=[1, 1, 0, 0]))
    assert error.value.status_code == 409
    assert not project(path, key.model_copy(update={"profile": "khác"})).versions
    project(path, write(key, 1, pads=[0, 0, 1, 0]))
    with pytest.raises(HTTPException):
        project(path, write(key))
    assert project(path, key).versions[0] == row.versions[0]
    with pytest.raises(ValidationError):
        write(key, pads=[0, 1, 2, 3])


def test_link_existing_only_by_choice_and_recover_both(tmp_path: Path) -> None:
    path = tmp_path/"local.db"
    migrate(path)
    book = Notebook(profile="Nhạc", project="Cũ")
    key = ProjectKey(**book.model_dump(), kind="demo")
    original = history(path, StudyLogWrite(**book.model_dump(), parent=0,
                        entry=sample("P06.01").model_copy(update={"state": "draft"})))
    old = backups.backup(path)
    assert project(path, key).existing
    assert not project(path, key.model_copy(update={"profile": "khác"})).existing
    with pytest.raises(HTTPException):
        project(path, write(key))
    saved = project(path, write(key).model_copy(update={"linked": True}))
    for blob, has_project in ((old, False), (backups.backup(path), True)):
        check = backups.recover(tmp_path, blob, "")
        recovered = backups.recover(tmp_path, blob, check.digest)
        copy = tmp_path/f"recovered-{recovered.identifier}.sqlite3"
        assert history(copy, book) == original
        if has_project:
            assert project(copy, key) == saved
        else:
            assert not project(copy, key).versions
    assert history(path, book) == original


def test_structural_changes_accept_different_lengths_but_not_renames() -> None:
    key = ProjectKey(profile="Học", project="Demo", kind="demo")
    a = dict(slot="A", seconds=63., digest="a"*64, peak=.7, rate=48000)
    b = dict(a, slot="B", seconds=88.)
    with pytest.raises(ValidationError):
        write(key, waves=[a, b])
    assert write(key, waves=[a, dict(b, digest="b"*64)]).data.waves[1].seconds == 88



def test_first_take_and_listening_sheets_are_scoped(tmp_path: Path) -> None:
    path = tmp_path/"private.db"
    migrate(path)
    key = ProjectKey(profile="Ca", project="Pop", kind="brief")
    notes = [{"key": "take", "value": "Giữ A"}, {"key": "region", "value": "0:18"},
             {"key": "wins", "value": "Rõ"}, {"key": "cost", "value": "Ít dày"},
             {"key": "level", "value": "Đã cân mức"}]
    review = [{"key": "r1_target", "value": "1"}, {"key": "r1_ab", "value": "A"}]
    with pytest.raises(HTTPException):
        project(path, write(key, answers=notes+review))
    with pytest.raises(HTTPException):
        project(path, write(key, answers=[{"key": "decision", "value": "Đổi"}]))
    project(path, write(key, answers=notes))
    assert project(path, write(key, 1, answers=notes+review)).versions[-1].revision == 2
    other = key.model_copy(update={"profile": "Khác"})
    with pytest.raises(HTTPException):
        project(path, write(other, answers=notes+review))
    assert not project(path, other).versions
    blob = backups.backup(path)
    copy = backups.recover(tmp_path, blob, backups.recover(tmp_path, blob, "").digest)
    assert project(tmp_path/f"recovered-{copy.identifier}.sqlite3", key) == project(path, key)


def test_paid_state_requires_real_paid_work(tmp_path: Path) -> None:
    path = tmp_path/"local.db"
    item = [{"key": "paid", "value": "2026-12-30"}]
    for kind in ("brief", "free"):
        key = ProjectKey(profile="Ca", project="Bài", kind=kind)
        with pytest.raises(HTTPException):
            project(path, write(key, answers=item))
    paid = ProjectKey(profile="Ca", project="Bài", kind="paid")
    assert project(path, write(paid, answers=item)).versions[0].revision == 1



@pytest.mark.parametrize("damage", ["stage", "revision", "review"])
def test_backup_refuses_dangling_or_impossible_project_state(tmp_path: Path, damage: str) -> None:
    import sqlite3
    from contextlib import closing

    path = tmp_path/"source.db"
    migrate(path)
    key = ProjectKey(profile="QA", project="Bài", kind="brief")
    project(path, write(key))
    with closing(sqlite3.connect(tmp_path/"source.db.songs.sqlite3")) as db, db:
        if damage == "revision":
            db.execute("UPDATE project_v16 SET revision=3")
        else:
            bad = write(key, stage=1 if damage == "stage" else 0,
                        answers=[] if damage == "stage" else [{"key":"r1_target","value":"9"}])
            db.execute("UPDATE project_v16 SET kind=?, data=?",
                       ("beat" if damage=="stage" else "brief", bad.data.model_dump_json()))
    with pytest.raises(ValueError):
        backups.backup(path)
    assert not list(tmp_path.glob("recovered-*"))




def test_first_request_can_save_and_backup_without_opening_home(tmp_path: Path) -> None:
    from fastapi.testclient import TestClient
    from api.main import create_app

    path = tmp_path/"unused.db"
    payload = write(ProjectKey(profile="pc", project="Thử", kind="beat"))
    with TestClient(create_app(path), base_url="http://127.0.0.1", headers={"x-classroom": "1"}) as client:
        response = client.post("/api/v1/projects16/save", json=payload.model_dump())
        assert response.status_code == 200
        raw = client.post("/api/v1/backup", json={})
        assert raw.status_code == 200
        snapshot = backups.recover(tmp_path, raw.content, "")
        assert snapshot.notebook
        assert any(c.title == "Phiên bản dự án thực hành" and c.count == 1 for c in snapshot.counts)

