"""New PC 15.0.1 regression cases. No provider call or real learner data."""
from io import BytesIO
import json
import mido
import numpy as np
import pytest
from coach import teacher15
from coach.inspection14 import revision
from tests.test_focus15 import render
from tests.test_review150 import ask, flags, http
from tests.test_teacher15 import valid


def preview(r):
    assert r.get("teacher15"), r.get("next_action")
    return r["teacher15"]["preview"]


@pytest.mark.parametrize("text,key,tempo", [
    ("Tăng thêm 8 BPM, à khoan, đừng làm gì cả.", "D", 88),
    ("Tăng thêm 8 BPM, hủy lệnh vừa rồi.", "D", 88),
    ("Tăng thêm 8 BPM, thôi bỏ đi, để y như cũ.", "D", 88),
    ("Chuyển sang Mi thứ, tăng 4 BPM, à không, giữ nguyên cả hai.", "D", 88),
    ("Giảm 4 BPM, đừng chuyển sang Mi thứ.", "D", 84),
], ids=["old-control","cancel","retract","both","partial-control"])
def test_night_draft(http, flags, text, key, tempo):
    base = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    result = ask(http, text, base)
    c = result["conversation"]["composition"]
    assert (c["key"], c["tempo"]) == (key, tempo), result["next_action"]


def test_night_targets(http, flags):
    r = ask(http, "Tăng velocity kick và snare, giảm lực hi-hat, đừng đổi tempo.")
    p = preview(r)
    assert sorted(p["steps"]) == sorted([
        "force kick +1 selection", "force snare +1 selection", "force hi-hat -1 selection"])
    assert "keep tempo loop" in p["constraints"]


def test_night_split(http, flags):
    r = ask(http, "Em muốn chuyển riêng clap ra Pattern 2, giữ hi-hat trong Pattern 1.")
    action = r["next_action"].lower()
    steps = " ".join(preview(r)["steps"]).lower()
    for value in (action, steps):
        assert "clap" in value and "hi-hat" in value, value
        assert "giữ clap" not in value and "chọn riêng nốt hi-hat" not in value, value


def test_night_length(http, flags):
    r = ask(http, "Đừng giảm velocity kick, chỉ rút ngắn nó thôi.")
    assert "kick" in r["next_action"].lower() and "hi-hat" not in r["next_action"].lower()
    assert preview(r)["steps"] == ["length kick -1 selection"]


def test_night_written_follow(http, flags):
    a = ask(http, "Cho kick mạnh hơn và hi-hat nhẹ hơn, giữ snare, giữ nguyên nhịp.")
    b = ask(http, "Cái sau em vẫn chưa nghe ra", a)
    c = ask(http, "Em đã solo rồi, nghe chung vẫn bị chìm", b)
    p = preview(c)
    assert p["focus"] == "hi-hat" and "solo hi-hat" in p["tried"], p
    assert "masked in mix" in p["reported"]
    assert {"keep tempo loop", "keep force snare"} <= set(p["constraints"])


def test_night_gain_scope(http):
    x = .32 * np.sin(2 * np.pi * 500 * np.arange(48000) / 48000)
    a, b = render(x), render(x / 2)
    r = http.post("/api/v1/inspect14", params=dict(ext="wav", size=len(a),
                  expected=revision(a), aligned=True, role="mix"),
                  content=a+b, headers={"x-teacher15":"preview"})
    assert r.status_code == 200 and r.json()["pair"]["same_shape"]
    packet = http.app.state.tickets15[r.json()["teacher15"]["id"]].packet
    data = valid(packet)
    data["action_ids"] = packet.preview()["actions"]
    data["hypothesis"] = "Có thể hai bản nghe giống nhau sau khi cân mức."
    assert teacher15.validate(packet, data)
    # Negative examples are deliberately synthetic, never quotes from Gemini.
    for claim in ("Có thể bản sau nghe rộng hơn vì có thêm tiếng piano.",
                  "Có thể bản sau nghe khác vì có thêm tiếng guitar."):
        with pytest.raises(ValueError):
            teacher15.validate(packet, dict(data, hypothesis=claim))


def drum(kick, hat, snare):
    f = mido.MidiFile(type=0, ticks_per_beat=480)
    tr = f.add_track()
    for pitch, v in [(36, kick), (42, hat), (38, snare)]:
        tr.append(mido.Message("note_on", channel=9, note=pitch, velocity=v))
        tr.append(mido.Message("note_off", channel=9, note=pitch, time=120))
    buf = BytesIO()
    f.save(file=buf)
    return buf.getvalue()


def test_night_trap_feedback(http):
    a = drum(70,85,90)
    outcomes = []
    for snare, ok in [(90,True),(86,False)]:
        r = http.post("/api/v1/inspect14", content=a+drum(84,76,snare),
            params=dict(ext="mid", size=len(a), expected=revision(a),
                        aligned=True, style="Trap", goal="groove"),
            headers={"x-teacher15":"preview"})
        assert r.status_code == 200
        obj = r.json()
        assert obj["drums"]["ok"] is ok
        p = preview(obj)
        content = json.dumps([p["steps"],p["facts"],p["constraints"]],
                             ensure_ascii=False).lower()
        outcomes.append(content)
    assert outcomes[0] != outcomes[1], outcomes
    for content in outcomes:
        assert "snare" in content and "dịch riêng đầu nốt" not in content
        assert "rút đuôi 808" not in content
