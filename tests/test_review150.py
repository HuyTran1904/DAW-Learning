"""PC15 acceptance probes for 202f76bb. Run from DAW-Learning's source root.

Copy to tests/test_review150.py and run:
    python -m pytest -q tests/test_review150.py --tb=short
Uses the repository's offline fixtures, a temporary DB, and synthetic signals.
No credentials or Google requests. Red tests are proposed acceptance criteria.
The two ordinary-clap checks are policy proposals, not authorization to share
a blind test. Never remove the guard on a genuine blind exercise.
"""
from io import BytesIO
import json
from urllib.parse import quote

import mido
import numpy as np
import pytest

from api.inspect14 import inspect
from coach import teacher15
from coach.focus15 import focus
from coach.inspection14 import revision
from tests.test_focus15 import render
from tests.test_review140 import flags, http  # noqa: F401  (pytest fixtures)
from tests.test_teacher15 import valid


def ask(client, text, previous=None):
    body = dict(question=text, daw="FL Studio", guided=True, rerank=False)
    if previous is not None:
        body.update(previous=previous["topic"], symbol=previous["symbol"],
                    conversation=previous["conversation"])
    r = client.post("/api/v1/mix-coach?size=0", headers={
        "x-question": quote(json.dumps(body)), "x-teacher15": "preview"})
    assert r.status_code == 200, r.text[:160]
    return r.json()


@pytest.mark.parametrize("question,key,bpm", [
    ("Đổi sang Mi thứ chỉ là một phương án, mình chưa muốn đổi.", "D", 88),
    ("Chuyển sang Mi thứ rồi giảm đi 4 BPM cho mình nhé.", "E", 84),
    ("Tăng thêm 8 BPM, à khoan, đừng làm gì cả.", "D", 88),
], ids=["keep-control", "apply-control", "cancel-tempo"])
def test_draft(http, flags, question, key, bpm):
    first = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    before = first["conversation"]["composition"]
    assert (before["key"], before["tempo"]) == ("D", 88)
    after = ask(http, question, first)["conversation"]["composition"]
    assert (after["key"], after["tempo"]) == (key, bpm), question


@pytest.mark.parametrize("question", [
    "Tăng velocity kick và giảm velocity hi-hat, giữ nguyên tempo.",
    "Cho kick đánh mạnh hơn và hi-hat nhẹ hơn, giữ nguyên nhịp.",
    "Trong Piano roll, tăng velocity cho kick, hi-hat thì giảm xuống, đừng đụng vào snare.",
], ids=["explicit-control", "natural", "ellipsis"])
def test_two_moves(http, flags, question):
    reply = ask(http, question)
    # If a future coach asks a specific clarifying question for ambiguous
    # dynamics, review that behavior before changing this acceptance test.
    t = reply.get("teacher15")
    assert t, reply["next_action"]
    p = t["preview"]
    assert set(p["steps"]) == {"force kick +1 selection", "force hi-hat -1 selection"}, (
        reply["next_action"], p["steps"])
    if "snare" in question:
        assert any("snare" in part for part in p["constraints"]), p["constraints"]


def test_length_not_force(http, flags):
    reply = ask(http, "Đừng tăng velocity kick, em chỉ muốn nó dài hơn.")
    step = reply["next_action"].casefold()
    assert any(s in step for s in ("dài", "mép phải", "cạnh phải", "trường độ")), step
    assert "hi-hat" not in step and "hi hat" not in step, step


@pytest.mark.parametrize("question", [
    "Tăng velocity kick và giảm velocity clap, giữ nguyên tempo.",
    "Tách riêng hi-hat khỏi clap trong Pattern 1 như thế nào?",
], ids=["clap-dynamics", "clap-pattern"])
def test_ordinary_clap_preview_policy(http, flags, question):
    # Proposed policy only for ordinary FL Studio knowledge questions.
    # A preview never implies that the user has given permission to send.
    result = ask(http, question)
    assert result["teacher15"], result["next_action"]
    assert not ask(http, "Đây là bài nghe mù ABX, cho em đáp án clap.")["teacher15"]


def test_wav_gain_only_cannot_justify_new_layers(http):
    x = .32 * np.sin(2 * np.pi * 500 * np.arange(48000) / 48000)
    a, b = render(x), render(.5 * x)
    r = http.post("/api/v1/inspect14", params=dict(ext="wav", size=len(a),
                  expected=revision(a), aligned=True, role="mix"),
                  content=a+b, headers={"x-teacher15": "preview"})
    assert r.status_code == 200, r.text[:160]
    result = r.json()
    assert result["pair"]["same_shape"]
    packet = http.app.state.tickets15[result["teacher15"]["id"]].packet
    candidate = valid(packet)
    candidate["action_ids"] = packet.preview()["actions"]
    candidate["hypothesis"] = "Có thể mức phát làm lệch lựa chọn."
    assert teacher15.validate(packet, candidate)
    # Synthetic example. This is not a quote from Google's live response.
    candidate["hypothesis"] = "Có thể hai bản khác nhau vì có thêm nhiều lớp nhạc."
    with pytest.raises(ValueError):
        teacher15.validate(packet, candidate)


def midi(offsets):
    f = mido.MidiFile(type=0, ticks_per_beat=480)
    track = f.add_track()
    previous = 0
    for bar, offset in enumerate(offsets):
        start = 1920 * bar + offset
        track.append(mido.Message("note_on", note=42, time=start-previous))
        track.append(mido.Message("note_off", note=42, time=64))
        previous = start+64
    b = BytesIO()
    f.save(file=b)
    return b.getvalue()


def test_midi_focus_describes_its_timestamp():
    a, b = midi([3, 5, 6]), midi([7, 10, 32])
    data = inspect(a+b, len(a), "mid", revision(a), True, None, None, None, None)
    assert [r["change"] for r in data["positions"]] == [4, 5, 26]
    card = focus(data, "Mix", "unknown", "auto")
    # Either the earliest or the largest change may be chosen. It must
    # appear in the text if it supplies the timestamp for that card.
    assert any(row["text"] in card["measured"] and
               abs(row["at"] - card["at"]) < 1e-6 for row in data["positions"]), (
        card["measured"], card["at"], data["positions"])
