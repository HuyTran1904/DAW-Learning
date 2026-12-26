"""Complete PC recovery using disposable SQLite files only."""
from contextlib import closing
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import json
import sqlite3

from fastapi.testclient import TestClient
import pytest

from api import backups
from api.classroom import migrate
from api.clap68 import Book, Take, ledger
from api.main import create_app
from api.selfstudy import StudyLogWrite, history
from api.song38 import SongRead, revisions
from coach.restore import checked_backup
from tests.study_fixtures import sample
from tests.test_song38 import draft


def test_all_databases_roundtrip(tmp_path: Path) -> None:
    path = tmp_path/"thử.sqlite3"
    migrate(path)
    song = draft(0, 1)
    key = SongRead(profile=song.profile, project=song.project, revision=0)
    versions = [revisions(path, draft(i, i+1)) for i in range(2)]
    clap = Book(profile=key.profile, project=key.project, style="pop", op="save",
                consent=True, a=Take(delta=[3]*16))
    state = ledger(path, clap)
    item = StudyLogWrite(profile=key.profile, project=key.project, parent=0,
                         entry=sample("A08.10").model_copy(update={"state":"draft","help":2}))
    expected = history(path, item)
    side = path.with_name(path.name + ".songs.sqlite3")
    with closing(sqlite3.connect(side)) as writer:
        writer.execute("PRAGMA journal_mode=WAL")
        writer.execute("PRAGMA wal_autocheckpoint=0")
        writer.execute("UPDATE self_v1 SET payload=payload")
        writer.commit()
        expected = history(path, item.model_copy(update={"parent":1,"entry":item.entry.model_copy(update={"help":3})}))
        blob = backups.backup(path)
    preview = backups.recover(tmp_path, blob, "")
    assert preview.notebook and not preview.legacy and not preview.identifier
    assert not list(tmp_path.glob("recovered-*"))
    counts = {row.title:row.count for row in preview.counts}
    assert counts["Phiên bản sáng tác"] == counts["Lượt lưu tự học"] == 2
    assert counts["Bài clap đã lưu"] == 1
    with pytest.raises(ValueError):
        backups.recover(tmp_path,blob,"bad")
    revisions(path,draft(2,3))
    restored = backups.recover(tmp_path,blob,preview.digest)
    copy = tmp_path / f"recovered-{restored.identifier}.sqlite3"
    for _ in range(2):
        migrate(copy)
        assert history(copy,key)==expected
        assert ledger(copy,clap.model_copy(update={"op":"read"}))==state
        assert [revisions(copy,key.model_copy(update={"revision":n})) for n in (1,2)]==versions
    assert revisions(copy,key)==versions[-1]
    assert revisions(path,key).revision==3


def test_legacy_and_fresh(tmp_path: Path) -> None:
    path = tmp_path/"library.sqlite3"
    migrate(path)
    raw,_ = checked_backup(path)
    with TestClient(create_app(path),base_url="http://localhost",headers={"x-classroom":"1"}) as client:
        response = client.post("/api/v1/backup")
        assert response.headers["content-type"]=="application/zip"
        for data,old in ((raw,True),(response.content,False)):
            preview=client.post("/api/v1/recover",content=data).json()
            assert preview["legacy"] is old and not preview["notebook"]
            assert client.post("/api/v1/recover?confirm="+preview["digest"],content=data).json()["identifier"]
        for data in (response.content[:-32],b"not-a-library"):
            assert client.post("/api/v1/recover",content=data).status_code==422


@pytest.mark.parametrize("change",["extra","digest","missing","counts","version"])
def test_invalid_package_cannot_publish(change: str, tmp_path: Path) -> None:
    path=tmp_path/"course"
    migrate(path)
    revisions(path,draft(0,1))
    with ZipFile(BytesIO(backups.backup(path))) as z:
        items={name:z.read(name) for name in z.namelist()}
    meta=json.loads(items["manifest.json"])
    if change=="extra":
        items["../stray"]=b"unexpected"
    elif change=="missing":
        del items["library.sqlite3.songs.sqlite3"]
    elif change=="digest":
        meta["files"]["library.sqlite3"]["sha256"]="0"*64
    elif change=="counts":
        meta["counts"]=[]
    else:
        meta["version"]=99
    items["manifest.json"]=json.dumps(meta).encode()
    out=BytesIO()
    with ZipFile(out,"w") as z:
        for name,data in items.items():
            z.writestr(name,data)
    blob=out.getvalue()
    with pytest.raises(ValueError):
        backups.recover(tmp_path,blob,backups.sha256(blob).hexdigest())
    assert not list(tmp_path.glob("recovered-*")) and not (tmp_path/"stray").exists()


def test_failed_publication_keeps_original(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    path=tmp_path/"live"
    migrate(path)
    revisions(path,draft(0,1))
    data=backups.backup(path)
    original=backups.os.link
    def fail(src: Path,dest: Path) -> None:
        if src.name==backups.MAIN:
            raise OSError("simulated failure")
        original(src,dest)
    monkeypatch.setattr(backups.os,"link",fail)
    with pytest.raises(OSError):
        backups.recover(tmp_path,data,backups.sha256(data).hexdigest())
    assert not list(tmp_path.glob("recovered-*"))
    assert backups.backup(path)
