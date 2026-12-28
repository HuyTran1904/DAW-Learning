"""Development only. Thirty contrasting pairs, forty three-turn sessions per mode."""
import pytest

from tests.test_review140 import ask, flags, http
from coach.clauses14 import parse


def pairs() -> list[tuple[str,str,str]]:
    result=[]
    for first,second in (("kick","hi-hat"),("snare","kick"),("hi-hat","snare"),("clap","kick"),("kick","snare")):
        for up,down in [
            ("Tăng velocity của X","giảm velocity của Y"),
            ("nâng lực đánh X","hạ lực đánh Y"),
            ("X velocity cao hơn","Y velocity thấp hơn"),
            ("increase X velocity","lower Y velocity"),
            ("tang vel X","giam vel Y"),
            ("tăng velocity X","giảm Y"),
        ]:
            for a,b in [(first,second),(second,first)]:
                question=f"{up.replace('X',a)}, {down.replace('Y',b)}, giữ tempo"
                result.append((question,a,b))
    return result


@pytest.mark.parametrize("q,up,down",pairs())
def test_two(http,flags,q:str,up:str,down:str) -> None:
    a=ask(http,q)
    steps=a["next_action"].lower().split("trong channel rack")
    assert any("kênh "+up in s and "cao hơn" in s for s in steps),steps
    assert any("kênh "+down in s and "thấp hơn" in s for s in steps),steps
    assert len(steps)==3 and "?" not in a["next_action"] and a["sources"] and a["verify"]


@pytest.mark.parametrize("target",["kick","snare","hi-hat","clap"])
@pytest.mark.parametrize("phrase",["Tăng velocity","Hạ velocity","Tăng dần velocity","Giảm dần velocity",
   "Nâng lực đánh","Giảm lực đánh","Tang vel","Giam vel","Increase velocity","Lower velocity"])
def test_three(http,flags,target:str,phrase:str) -> None:
    a=ask(http,phrase+" "+target)
    up=phrase.startswith(("Tăng","Nâng","Tang","Increase"))
    cue="cao" if up else "thấp"
    assert "kênh "+target in a["next_action"] and cue in a["next_action"]
    other="snare" if target!="snare" else "hi-hat"
    b=ask(http,"Làm giống vậy nhưng cho "+other,a)
    assert "kênh "+other in b["next_action"] and cue in b["next_action"]
    assert ("dần theo" in b["next_action"])==("dần" in phrase)
    c=ask(http,"Vậy làm tiếp sao?",b)
    assert other in c["next_action"] and c["verify"] and not c["clips"]


def test_units() -> None:
    x,y=parse("Tăng velocity kick 15%, giảm gain bass 2.5 dB")
    assert (x.value,x.unit,y.value,y.unit)==(15,"%",2.5,"db")
    assert x.start==0 and y.start>0
