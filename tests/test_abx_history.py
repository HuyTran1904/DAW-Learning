from pathlib import Path
from dataclasses import asdict
from datetime import date
import json
import sqlite3

import pytest
from streamlit.testing.v1 import AppTest

from coach.abx_history import HEADER, EXTENDED, guidance, history, parse, remove, save
from coach.history import database
from coach.learner_report import learner_report
from coach.restore import restore
from coach.settings_ui import checked_backup, erase_library
from coach.weekly import add_minutes, assigned, logged_minutes
from coach.weekly_goals import Targets, load as targets, save as save_targets


def sample(token: str = "a"*32, score: int = 5, metric: str = "bass", mode: str = "1") -> bytes:
    lines = [EXTENDED if token else HEADER]
    for i in range(1, 9):
        extra = f",{token},{metric},{mode}" if token else ""
        lines.append(f"{i},A,{'A' if i <= score else 'B'},{int(i <= score)},2,3,0.5,0,0"+extra)
    return "\n".join(lines).encode()


def test_import_replay_conflict_and_old_export(tmp_path: Path) -> None:
    path = tmp_path/"library"
    assert save(path, sample(), "player")
    assert not save(path, sample())
    with pytest.raises(ValueError, match="Mã ABX"):
        save(path, sample(score=4))
    assert save(path, sample(""))
    assert not save(path, sample("").replace(b"0.5", b"0.50"))
    old, new = history(path)
    assert not old.session.metric and not old.session.matched
    assert parse(old.session.export().encode()) == old.session
    assert new.origin == "player" and new.session.score == 5
    assert "5/8" in guidance([new]) and "Chọn cùng" in guidance([new, old])
    assert remove(path, old) and not remove(path, old)
    assert history(path) == [new]


def test_erase_coverage_and_rollback_on_interrupted_cleanup(tmp_path: Path) -> None:
    path = tmp_path/"isolated.db"
    day = date(2026, 12, 18)
    save(path, sample(), "player")
    add_minutes(path, day, 8, None, skill="pulse")
    save_targets(path, day, Targets(90, 3), Targets())
    backup, _ = checked_backup(path)
    with database(path) as conn:
        conn.execute("""CREATE TRIGGER interrupt_cleanup BEFORE DELETE ON abx_sessions
                        BEGIN SELECT RAISE(ABORT, 'test failure'); END""")
    with pytest.raises(sqlite3.IntegrityError, match="test failure"):
        erase_library(path)
    assert assigned(path, day) == {"pulse": 8} and logged_minutes(path, day) == 8
    assert targets(path, day) == Targets(90, 3) and len(history(path)) == 1
    with database(path) as conn:
        conn.execute("DROP TRIGGER interrupt_cleanup")
    erase_library(path)
    assert not history(path) and not assigned(path, day)
    assert logged_minutes(path, day) is None and targets(path, day) == Targets()
    snapshot = tmp_path/"old.db"
    snapshot.write_bytes(backup)
    assert assigned(snapshot, day) == {"pulse": 8} and len(history(snapshot)) == 1


@pytest.mark.parametrize("before,after", [
    (b"1,A,A,1", b"1,A,A,0"), (b"2,A,A", b"1,A,A"), (b"3,A,A", b"3,X,A"),
    (b"0.5", b"NaN"), (b"0.5", b"9"), (b"0.5", b"-1"), (b"bass", b"pitch"),
    (b",2,3,", b",2,4,"), (b"0.5", b"=SUM(1)"), (b"trial", b"\xff")])
def test_reject_invalid_session_before_write(tmp_path: Path, before: bytes, after: bytes) -> None:
    path = tmp_path/"library"
    with pytest.raises(ValueError):
        save(path, sample().replace(before, after, 1))
    assert not path.exists()


def test_abx_backup_legacy_restore_and_corruption(tmp_path: Path) -> None:
    path, backup, target = [tmp_path/n for n in ("source", "backup", "target")]
    with database(path):
        pass
    assert checked_backup(path)[1]["Phiên ABX"] == 0
    save(path, sample(score=3))
    raw, counts = checked_backup(path)
    assert counts["Phiên ABX"] == 1
    backup.write_bytes(raw)
    restore(backup, target)
    assert history(target) == history(path)
    assert "Tăng độ lệch" in guidance(history(path))
    with database(backup) as conn:
        conn.execute("UPDATE abx_sessions SET payload='bad'")
    with pytest.raises(ValueError):
        restore(backup, target)
    assert history(target) == history(path)
    save(path, sample("b"*32, mode="0"))
    assert "Cân loudness" in guidance(history(path)[:1])


def test_history_filter_followup_and_removal(tmp_path: Path) -> None:
    path = tmp_path/"library"
    save(path, sample(), "player")
    save(path, sample("c"*32, metric="side", mode="0"))
    app = AppTest.from_string(
        f"from pathlib import Path\nfrom coach.ear_training_ui import ear_page\near_page(Path({str(path)!r}))",
        default_timeout=10,
    )
    app.run()
    app.selectbox(key="ear_topic").set_value("Lịch sử ABX").run()
    assert not app.exception and len(app.dataframe[0].value) == 2
    app.selectbox[1].set_value("Năng lượng Side").run()
    assert len(app.dataframe[0].value) == 1 and len(app.dataframe[1].value) == 8
    next(b for b in app.button if b.label.startswith("Luyện thêm")).click().run()
    assert app.selectbox(key="ear_topic").value == "Mono và stereo"
    app.selectbox(key="ear_topic").set_value("Lịch sử ABX").run()
    assert next(b for b in app.button if b.label.startswith("Xóa phiên")).disabled
    next(c for c in app.checkbox if c.label.startswith("Tôi muốn xóa")).check().run()
    next(b for b in app.button if b.label.startswith("Xóa phiên")).click().run()
    assert not app.exception and len(history(path)) == 1


def test_periods_separate_imports_and_hide_private_details(tmp_path: Path) -> None:
    path = tmp_path/"library"
    for i, stamp in enumerate(("11T23:59:59", "12T00:00:00", "12T23:59:59", "18T23:59:59", "19T00:00:00")):
        token = str(i)*32
        save(path, sample(token, i), "csv" if i == 3 else "player")
        with database(path) as conn:
            conn.execute("UPDATE abx_sessions SET saved=? WHERE token=?", (f"2026-12-{stamp}+07:00", token))
    today = date(2026, 12, 18)
    report = learner_report(path, today, 7)
    csv, player = report.abx
    assert csv.origin == "csv" and csv.sessions == 1 and csv.correct == 3
    assert player.sessions == 2 and player.days_saved == 1 and player.correct == 3
    assert player.previous_sessions == 1 and player.previous_correct == 0
    assert learner_report(path, today, 28).abx[1].sessions == 3
    exported = json.dumps(asdict(report)["abx"])
    assert all(field not in exported for field in ("token", "cue", "answers", "gain", "1"*32))
    with database(path) as conn:
        conn.execute("UPDATE abx_sessions SET payload='invalid'")
    assert learner_report(path, today, 7).abx is None


def test_abx_profile_opens_ear_library(tmp_path: Path) -> None:
    path = tmp_path/"library"
    save(path, sample(), "player")
    app = AppTest.from_string(
        f"from pathlib import Path\nfrom coach.practice_ui import report_panel\nreport_panel(Path({str(path)!r}))",
        default_timeout=10,
    )
    app.run()
    assert not app.exception and app.dataframe[0].value.iloc[0]["Đúng / lượt"] == "5/8"
    next(b for b in app.button if b.label == "Xem các phiên ABX").click().run()
    assert app.session_state["page"] == "Luyện tai" and app.session_state["ear_topic"] == "Lịch sử ABX"
