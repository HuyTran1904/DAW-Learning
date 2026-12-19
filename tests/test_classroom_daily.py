from io import BytesIO
from pathlib import Path
from uuid import uuid4

import numpy as np
import pytest
import soundfile as sf

pytest.importorskip("fastapi")
from api import daily
from api.classroom import Conflict


def test_daily_signal_and_retries(tmp_path: Path) -> None:
    path = tmp_path / "test.sqlite3"
    key = uuid4()
    assert not daily.trial(path, key).answer
    a, b, x = [daily.wave(path, key, k) for k in "ABX"]
    assert daily.wave(path, key, "X") == x and x in (a,b)
    left, right = [sf.read(BytesIO(raw))[0] for raw in (a,b)]
    assert np.linalg.norm(left) == pytest.approx(np.linalg.norm(right), rel=1e-4)
    ratio = abs(np.fft.rfft(right) / np.fft.rfft(left))
    assert 20*np.log10(ratio[2500*4]/ratio[55*4]) == pytest.approx(-6,abs=.1)
    guess = daily.DailyAnswer(guess="A" if x == a else "B")
    for _ in range(2):
        result = daily.trial(path, key, guess)
        assert result.correct == result.total == result.today == 1
    with pytest.raises(Conflict):
        daily.trial(path,key,daily.DailyAnswer(guess="study"))
    assert daily.trial(path,uuid4(),daily.DailyAnswer(guess="study")).total == 1


def test_day_boundary_and_recovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from api import backups, classroom
    from datetime import datetime, timezone

    path = tmp_path / "trial.sqlite3"
    classroom.migrate(path)
    key = uuid4()

    class Clock(datetime):
        hour = 16

        @classmethod
        def now(cls, tz=None) -> datetime:
            return datetime(2026, 12, 19, cls.hour, 59 if cls.hour == 16 else 0,
                            tzinfo=timezone.utc).astimezone(tz)

    monkeypatch.setattr(daily, "datetime", Clock)
    answer = daily.DailyAnswer(guess="B")
    assert daily.trial(path, key, answer).today == 1
    Clock.hour = 17
    assert daily.trial(path, key, answer).today == 0
    assert daily.trial(path, uuid4(), answer).today == 1
    raw = backups.backup(path)
    check = backups.recover(tmp_path, raw, "")
    copy = backups.recover(tmp_path, raw, check.digest)
    restored = tmp_path / f"recovered-{copy.identifier}.sqlite3"
    state = daily.trial(restored, key)
    assert state.total == 2 and state.today == 1 and state.guess == "B"
    assert daily.wave(restored, key, "X") == daily.wave(path, key, "X")
