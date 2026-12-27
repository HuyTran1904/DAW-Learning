"""Run from the repo root. All requests stay in the in-process ASGI app."""
import json
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient
from api.main import create_app
from coach import knowledge as kb


@pytest.fixture(scope="module")
def http(tmp_path_factory):
    folder = tmp_path_factory.mktemp("review130")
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



@pytest.mark.parametrize("text,key,tempo", [
    ("Tăng lên 100 BPM ổn ko?", "D", 88),
    ("Đang nghĩ đến chuyện tăng lên 100 BPM, chưa chốt đâu nhé.", "D", 88),
    ("Chưa cần sửa gì nhé. Tăng lên 100 BPM chỉ là ví dụ thôi.", "D", 88),
    ("Bạn thấy thế nào về việc đổi sang Mi thứ?", "D", 88),
    ("Tăng lên 100 BPM có hợp không?", "D", 88),
    ("Bạn tăng giúp mình thêm 5 BPM nhé?", "D", 93),
    ("Đừng tăng tempo. Chỉ đổi sang Mi thứ thôi.", "E", 88),
], ids=["short", "tentative", "example", "ask-key", "keep", "plus-five", "key-only"])
def test_intent(http, flags, text, key, tempo):
    first = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    c = first["conversation"]["composition"]
    assert (c["key"], c["tempo"]) == ("D", 88)
    result = ask(http, text, first)["conversation"]["composition"]
    assert (result["key"], result["tempo"]) == (key, tempo), text


@pytest.mark.parametrize("text", [
    "Em muốn tăng độ dài nốt và giảm velocity, làm thế nào?",
    "Giảm velocity của hi-hat mà không tăng tốc độ bài thì làm sao?",
    "Em muốn giảm velocity của hi-hat nhưng đừng đổi swing.",
], ids=["length-force", "force-not-speed", "force-only"])
def test_lower_velocity(http, flags, text):
    action = ask(http, text)["next_action"].casefold()
    assert "velocity" in action and "cột lực cao dần" not in action, action
    assert any(w in action for w in ("thấp", "giảm", "xuống", "nhẹ", "hạ")), action


def test_excluded_tool(http, flags):
    text = "Em muốn nén bass theo kick nhưng không dùng Fruity Limiter."
    action = ask(http, text)["next_action"].casefold()
    # Narrow regression only. A passing answer can still be unhelpful.
    assert "mở fruity limiter trên bass" not in action, action


def test_deselect_not_timing(http, flags):
    text = "Lỡ bấm Ctrl A trong Piano roll thì bỏ chọn hết làm sao?"
    action = ask(http, text)["next_action"].casefold()
    assert any(w in action for w in ("bỏ chọn", "hủy chọn", "deselect", "ctrl+d")), action
