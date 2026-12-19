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
