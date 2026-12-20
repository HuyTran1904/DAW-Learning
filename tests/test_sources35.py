from collections import Counter
from pathlib import Path

import pytest

from coach import knowledge as kb
from coach.review import can_embed, passage, validate


def test_exercise_permissions_and_evidence() -> None:
    rows=kb.catalog()
    assert validate(rows)["valid"]==len(rows)
    eligible=[r for r in rows if can_embed(r)]
    assert len({passage(r) for r in eligible})==len(eligible)
    assert Counter(r["publisher"] for r in eligible)["Ableton"]>=19
    for r in eligible:
        assert r["rights"]["embed"] is False and not r["rights"]["training"]
        assert all(r[field] for field in ("objective","section","level","author","publisher",
            "technical","beginner","review","retrieved_at","checksum","revision"))
        assert not can_embed(dict(r,exercise_rights={}))
        with pytest.raises(ValueError):
            passage(dict(r,exercise_rights={}))
    assert all(not can_embed(r) for r in rows if not r.get("explanation_author"))


@pytest.mark.parametrize("concept,expected",[
    ("backbeat","backbeats"),("ngũ cung","pentatonic"),("octatonic","octatonic"),
    ("thang toàn cung","whole-tone"),("điệu thức","modes"),("pelog","pelog"),
    ("bộ tiếng trống","what-are-these-sounds"),("đếm ô nhịp","bars"),
    ("Arpeggio bass","oblivion"),("19 EDO","19-tone"),
])
def test_music_source(concept: str, expected: str, tmp_path: Path) -> None:
    version,rows=kb.search("Muốn thử "+concept+" thì bắt đầu thế nào?",tmp_path)
    assert version and rows and rows[0]["id"]=="lm-"+expected
    assert rows[0]["url"].startswith("https://learningmusic.ableton.com/")
