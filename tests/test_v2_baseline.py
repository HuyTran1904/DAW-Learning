"""V1 storage contract before adding V2 tables."""
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
import sqlite3

import pytest

from coach.history import database
from coach.progress import SCHEMA, LessonProgress, load_progress, save_progress
from coach.restore import restore
from coach.settings_ui import checked_backup


@pytest.mark.parametrize("legacy", [True, False])
def test_v1_reopen(tmp_path: Path, legacy: bool) -> None:
    source = tmp_path / "practice.sqlite3"
    with database(source) as db:
        if legacy:
            db.execute(SCHEMA)
            db.execute("INSERT INTO lesson_progress VALUES ('pulse',1,0,0,'Sách','Nhịp đều')")
    if not legacy:
        assert not load_progress(source)
        save_progress(source, "pulse", LessonProgress(True, True, evidence="Nhịp đều"))
    expected = asdict(load_progress(source)["pulse"])
    assert bool(expected["updated"]) != legacy
    snapshot = tmp_path / "backup.sqlite3"
    data, counts = checked_backup(source)
    snapshot.write_bytes(data)
    target = tmp_path / "Phục hồi" / source.name
    target.parent.mkdir()
    restore(snapshot, target)
    assert checked_backup(target)[1] == counts
    assert {k: asdict(v) for k, v in load_progress(target).items()} == {"pulse": expected}
    snapshot.write_bytes(data[:35])
    before = target.read_bytes()
    with pytest.raises((sqlite3.DatabaseError, ValueError)):
        restore(snapshot, target)
    assert target.read_bytes() == before
    save_progress(target, "pulse", LessonProgress(True, True, True, evidence="Đã thử lại"))
    with closing(sqlite3.connect(target)) as db:
        assert db.execute("SELECT count(*) FROM lesson_progress").fetchone() == (1,)
    assert load_progress(target)["pulse"].steps == 3
    assert asdict(load_progress(source)["pulse"]) == expected
