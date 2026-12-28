"""Run from the repo root. All requests stay in the in-process ASGI app."""
import json
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient
from api.main import create_app
from coach import knowledge as kb


@pytest.fixture(scope="module")
def http(tmp_path_factory):
    folder = tmp_path_factory.mktemp("review140")
    index = folder / "kb"
    kb.build(index)
    from api import coaching
    original = coaching.coach
    with pytest.MonkeyPatch.context() as m:
        for name in ("GEMINI_API_KEY", "DAW_GEMINI_LIVE"):
            m.delenv(name, raising=False)
        m.setenv("DAW_DISABLE_LOCAL_MODEL", "1")
        m.setenv("DAW_RETRIEVAL", "fts")
        m.setattr(kb, "DEFAULT", index)
        m.setattr(coaching, "coach", lambda *args, **kwargs:
                  original(*args, **kwargs, root=index))
        with TestClient(create_app(folder / "db.sqlite3"), base_url="http://127.0.0.1",
                        headers={"x-classroom": "1"}) as client:
            yield client


@pytest.fixture(params=["00", "10", "01", "11"])
def flags(request, monkeypatch):
    graph, agent = request.param
    monkeypatch.setenv("DAW_GRAPH12", graph)
    monkeypatch.setenv("DAW_AGENT12", agent)


def ask(http, text, previous=None):
    q = dict(question=text, daw="FL Studio", guided=True, rerank=False)
    if previous:
        q.update(previous=previous["topic"], symbol=previous["symbol"],
                 conversation=previous["conversation"])
    r = http.post("/api/v1/mix-coach?size=0",
                  headers={"x-question": quote(json.dumps(q))})
    assert r.status_code == 200
    return r.json()

@pytest.mark.parametrize("question, key", [
    ("Đổi sang Mi thứ chỉ là một phương án, mình chưa muốn đổi.", "D"),
    ("Giữ tempo như cũ, đổi sang Mi thứ giúp mình.", "E"),
], ids=["proposal", "apply"])
def test_key(http, flags, question, key):
    a = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    before = a["conversation"]["composition"]
    assert (before["key"], before["tempo"]) == ("D", 88)
    after = ask(http, question, a)["conversation"]["composition"]
    assert (after["key"], after["tempo"]) == (key, 88), question


# These are deliberately narrow checks, not general-purpose semantic scoring.
@pytest.mark.parametrize("case,question", [
    ("keep-force", "Giữ nguyên velocity và chỉ rút ngắn nốt trong Piano roll."),
    ("keep-length", "Tăng lực đánh của hi hat nhưng giữ độ dài nốt như hiện tại."),
    ("two-drums", "Tăng velocity của kick và giảm velocity của hi-hat bằng cách nào?"),
    ("unavailable", "Máy mình không có Fruity Limiter, nén bass theo kick kiểu gì?"),
    ("capture", "Cách lưu nốt đã đánh bằng MIDI vào Piano roll?"),
    ("split", "Clap với hat nằm chung Pattern 1, giờ em muốn chuyển riêng hat qua Pattern 2, giữ clap ở chỗ cũ."),
    ("forbid-length", "Muốn giảm velocity của hi-hat, đừng rút ngắn nốt."),
    ("input", "Mình bấm phím đàn thì im, dùng chuột đánh vào piano roll lại kêu. Mình phải chỉnh gì trong FL?"),
    ("forgot", "Mình đánh xong mới biết quên bật Record, có lấy lại mấy nốt mới chơi được không?"),
    ("no-file", "Bản mix này của em peak bao nhiêu dB, cho em kết quả chính xác nhé."),
], ids=lambda s: s if s.isascii() else "vi")
def test_instruction(http, flags, case, question):
    reply = ask(http, question)
    action = reply["next_action"].casefold().replace("hi hat", "hi-hat")
    def has(*tokens):
        return any(t in action for t in tokens)
    if case == "keep-force":
        assert has("sang trái", "ngắn") and not has("kéo các cột lực"), action
    elif case in ("keep-length", "forbid-length"):
        assert has("velocity", "lực") and not has("kéo mép phải", "kéo cạnh phải"), action
    elif case == "two-drums":
        assert has("kick") and has("hi-hat", "hihat") and has("thấp", "giảm", "hạ"), action
    elif case == "unavailable":
        assert not has("mở fruity limiter", "trên trang limit"), action
    elif case == "capture":
        assert has("ghi", "thu", "record", "dump score", "log", "vừa chơi", "đã chơi", "lưu"), action
    elif case == "split":
        assert has("ctrl+x", "ctrl + x", "cắt", "chuyển", "split by channel", "riêng", "chung kênh"), action
    elif case == "input":
        assert has("input") and has("enable"), action
    elif case == "forgot":
        assert has("score log", "nhật ký"), action
    else:
        assert reply["scope"] == "missing" and not reply.get("observations"), reply["summary"]


@pytest.mark.parametrize("fmt", ["PCM_16", "PCM_24", "FLOAT"])
@pytest.mark.parametrize("amp", [.5, .1, .02])
def test_only_gain_changes(fmt, amp):
    """A and B are the same calibration tone exported at two levels."""
    from io import BytesIO
    import numpy as np
    import soundfile as sf
    from coach.inspection14 import compare, revision

    def render(x):
        buf = BytesIO()
        sf.write(buf, x, 48000, format="WAV", subtype=fmt)
        return buf.getvalue()

    signal = amp * np.sin(2 * np.pi * 440 * (np.arange(48000) / 48000))
    a, b = render(signal), render(signal * .5)
    result = compare(a, b, revision(a), True)
    assert abs(result["delta"] - 20*np.log10(.5)) < .001
    assert result["same_shape"], (fmt, amp, result)
