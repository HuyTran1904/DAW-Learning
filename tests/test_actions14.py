"""Checks on final answers, not merely the first source."""
import json

import pytest
from test_review130 import ask, flags, http
from tools.dev14 import development, dialogues

INIT = "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM"


@pytest.mark.parametrize("prompt,sid,needed,forbidden",[
    ("Lo Ctrl+A trong Piano roll, bo chon sao?", "edit", ("Ctrl+D","Piano roll","bỏ chọn"), ("timing",)),
    ("Chuột bấm có tiếng nhưng phím đàn ngoài im", "midi", ("Input","Enable","MIDI activity","kênh"), ("F7",)),
    ("Bấm chuột nghe được, phím đàn không kêu", "midi", ("Input","Enable","?"), ("F7",)),
    ("Ghi nốt MIDI từ bây giờ vào pattern", "record", ("Notes","Record","Play","Stop","Piano roll"), ("Dump",)),
    ("Quên ghi, muốn lấy nốt MIDI vừa chơi", "score-log", ("Dump score log","đệm","Piano roll"), ("chắc chắn lấy",)),
    ("Lưu project chứa nốt MIDI ở bản Trial", "zip", ("Trial","mở lại","Save","FLP"), ("Dump",)),
    ("Tách riêng hi-hat khỏi Clap sang pattern mới", "pattern", ("Clap","bản sao","velocity","độ dài","vị trí","mute","trùng"), ("Swing","FPC")),
    ("Hi-hat nghe chói nhưng không dùng EQ", "sampler", ("mẫu","cùng mức","A/B"), ("FPC","swing"," EQ")),
    ("Hi hat nhỏ quá thì nên thử gì?", "balance", ("gain","âm sắc","cùng mức"), ("FPC","swing")),
    ("Trong NewTone chỉnh dao động cao độ của nốt ngân", "newtone", ("Pitch variation","Giữ nguyên Formant"), ("kéo nhẹ điều khiển Formant",)),
    ("Trong NewTone đổi màu nguyên âm", "tune-vowel", ("điều khiển Formant","cao độ"), ("Pitch variation",)),
])
def test_windows(http,flags,prompt,sid,needed,forbidden):
    a=ask(http,prompt)
    assert a["sources"] and a["sources"][0]["id"].startswith("fl-"+sid+":"), a["next_action"]
    text=" ".join([a["next_action"],a["verify"],a["explanation"]])
    assert all(s in text for s in needed),text
    assert not any(s in text for s in forbidden),text
    assert a["limitations"] and a["verify"]


def test_constraint_lifetime(http,flags):
    prior=None
    for prompt in ("Nén bass theo kick, đừng dùng Fruity Limiter","Vậy làm tiếp thế nào?","Sidechain bass theo kick thì sao?"):
        prior=ask(http,prompt,prior)
        assert "fruity limiter" not in json.dumps(prior,ensure_ascii=False).lower()
        assert "plugin" in prior["next_action"] and prior["next_action"].count("?")==1
        assert not prior["practice13"]
    assert "CEIL" in ask(http,"Chặn peak trên Master với Fruity Limiter",prior)["next_action"]


def check(http,prior,goal,text):
    a=ask(http,text,prior)
    if len(goal)==2 and set(goal)<=set("+-0"):
        action=a["next_action"]
        for sign,(plus,minus,term,sid) in zip(goal,[("sang phải","sang trái","mép phải","fl-edit"),
                                                   ("cao hơn","thấp hơn","Velocity","fl-velocity")],strict=True):
            assert (term in action)==(sign!="0"),action
            if sign!="0":
                assert (plus in action,minus in action)==(sign=="+",sign=="-"),action
                assert any(s["id"].startswith(sid+":") for s in a["sources"])
        assert "dần" not in action and not a["clips"]
        return a
    old=prior["conversation"]
    new=a["conversation"]
    if goal=="keep" or goal.startswith("p"):
        assert new==old and bool(a["clips"])==goal.startswith("p"),(goal,text,new)
        if goal.startswith("p"):
            assert goal[1:]+" BPM" in a["summary"] and a["preview_revision"]
    else:
        if goal=="undo":
            assert new["composition"]==old["undo"] and new["undo"] is None
        else:
            delta=({"tempo":int(goal)} if goal.isdigit() else {"bars":int(goal[4:])} if goal.startswith("bars") else {"key":goal})
            assert new and new["composition"]=={**old["composition"],**delta},(goal,text,new)
            assert new["undo"]==old["composition"]
        assert new["revision"]!=old["revision"] and not a["preview_revision"]
    return a


@pytest.mark.parametrize("goal,text",development())
def test_pair(http,flags,goal,text):
    base=None if set(goal)<=set("+-0") else ask(http,INIT)
    check(http,base,goal,text)


@pytest.mark.parametrize("turns",dialogues())
def test_three(http,flags,turns):
    prior=ask(http,INIT)
    for goal,text in turns:
        prior=check(http,prior,goal,text)
