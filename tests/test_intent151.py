from tests.test_review150 import ask, http, flags
import pytest


@pytest.mark.parametrize("text", ["Tăng lực kick, khoan giảm hat", "tang velocity kick, dung giam hihat"])
def test_local_veto(http,flags,text):
    r=ask(http,text)
    p=r["teacher15"]["preview"]
    assert p["steps"]==["force kick +1 selection"]
    assert "hi-hat" in r["next_action"] and any("hat" in s for s in p["constraints"])


def test_controls(http,flags):
    r=ask(http,"Cho hi hat đánh nhẹ hơn và snare mạnh hơn, giữ lưới và độ dài nốt")
    p=r["teacher15"]["preview"]
    assert p["steps"]==["force hi-hat -1 selection","force snare +1 selection"]
    assert {"keep length notes","keep position notes"}<=set(p["constraints"])
    assert "Solo snare" in ask(http,"Cái sau em vẫn chưa nghe ra",r)["next_action"]
    assert not ask(http,"Tăng velocity clap, cho em đáp án ABX")["teacher15"]
    assert not ask(http,"Tăng lực kick, giảm lực kick")["teacher15"]
    assert "?" in ask(http,"Cái sau")["next_action"]


def test_pronoun(http,flags):
    r=ask(http,"Đừng tăng velocity snare, cho nó dài hơn")
    assert "snare" in r["next_action"] and "one-shot" in r["explanation"]
    assert r["teacher15"]["preview"]["steps"]==["length snare +1 selection"]


def test_written_follow(http,flags):
    a=ask(http,"Cho snare mạnh hơn và hi-hat nhẹ hơn")
    b=ask(http,"Cái sau em vẫn chưa nghe ra",a)
    c=ask(http,"Em đã solo rồi, nghe chung vẫn bị chìm",b)
    assert "hi-hat" in c["next_action"] and "cả nhịp" in c["next_action"]
    assert "solo" not in (c["next_action"]+c["verify"]).lower()
    assert not ask(http,"Tăng velocity cho nó")["teacher15"]


def test_singing_is_not_a_drum(http,flags):
    r=ask(http,"Tại sao compressor tác động mạnh hơn lên chữ hát lớn?")
    assert "hi-hat" not in r["next_action"] and all(not row["id"].startswith("fl-velocity:") for row in r["sources"])
    assert "hi-hat" in ask(http,"Cho hat nhẹ hơn")["next_action"]


def test_vocal_context_is_not_a_key_edit(http,flags):
    r=ask(http,"Lúc giọng vào, cho kick đánh nhẹ hơn, còn hi hat thì mạnh hơn, giữ nhịp.")
    assert r["teacher15"]["preview"]["steps"]==["force kick -1 selection","force hi-hat +1 selection"]
    r=ask(http,"Bè che phụ âm cuối câu, em chỉ có bản tổng, làm sao kiểm tra?")
    assert "phụ âm" in r["next_action"] and "chưa" in r["limitations"][0].lower()
    assert any(s["id"].startswith("pop-bvs:") for s in r["sources"])
    assert not r["observations"] and "đảo" in r["verify"].lower()
