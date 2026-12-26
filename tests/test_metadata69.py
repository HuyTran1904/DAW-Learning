from pathlib import Path
from coach.practice_score import Note,Score
from tools.metadata69 import collect,measure
import pytest


def test_measure_without_naming_drummer_or_copying_hits(tmp_path:Path)->None:
    raw=Score(120,1,(Note(0,90,36),Note(0,120,42),Note(480,30,39)),("A",)).midi()
    assert measure(raw)==dict(ppq=480,attacks=3,distinct_ticks=2,first=0,last=480,unit="ticks",instrument_inference=False)
    path=tmp_path/"not-source.zip"
    path.write_bytes(raw)
    with pytest.raises(ValueError):
        list(collect(path))
