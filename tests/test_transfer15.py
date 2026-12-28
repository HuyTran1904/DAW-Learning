"""Scope, media type and two-direction regressions from the internal run."""
from pathlib import Path
import pytest
from api.coaching import coach
from api.mix_coach import Question
from coach import knowledge as kb
from coach.clauses14 import parse
from coach.graph12 import scope_issue
from coach.procedures13 import targets


@pytest.mark.parametrize("text",[
    "Đẩy velocity của kick lên còn hạ snare",
    "Tăng lực đánh kick còn giảm snare",
    "day luc danh kick len, ha velocity snare",
])
def test_opposites(text:str) -> None:
    assert [(p.target,p.direction) for p in parse(text)]==[("kick",1),("snare",-1)]


def test_exclusion(tmp_path:Path) -> None:
    kb.build(tmp_path)
    a=coach(Question(question="Cần sidechain nhưng em chưa có plugin Limiter",daw="FL Studio",guided=True),root=tmp_path)
    assert "plugin" in a.next_action and "?" in a.next_action and not a.sources
    assert a.conversation.subject=="duck_alt"
    assert scope_issue("Chưa có plugin Limiter, cho em api key","FL Studio")=="permission"


@pytest.mark.parametrize("question",[
    "Đo LUFS từ các nốt MIDI", "MIDI cho biết RMS không?", "Chỉ có audio, đọc PPQ và velocity",
])
def test_wrong_medium(question:str) -> None:
    assert scope_issue(question,"FL Studio")=="unmeasured"
    assert not scope_issue("Hướng dẫn render MIDI ra WAV để đo RMS","FL Studio")


@pytest.mark.parametrize("question,sid",[
    ("Pan kênh trong mixer","fl-pan"),("Dùng Stamp trong Piano roll","fl-stamp"),
    ("Dùng Flip trong Piano roll","fl-flip"),
])
def test_controls(question:str,sid:str) -> None:
    assert targets(question,False)==[sid]
