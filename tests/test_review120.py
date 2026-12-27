"""Run from the repo root. All requests stay in the in-process ASGI app."""
import json
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient
from api.main import create_app
from coach import knowledge as kb


@pytest.fixture(scope="module")
def http(tmp_path_factory):
    folder = tmp_path_factory.mktemp("review120")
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


@pytest.mark.parametrize("text,expected", [
    ("Tăng lên 100 BPM có hợp không?", 88),
    ("Tăng lên 100 BPM có nhanh quá không?", 88),
    ("Bạn có nghĩ tăng lên 100 BPM là hợp lý không?", 88),
    ("Mình đang cân nhắc tăng lên 100 BPM, cho mình xin ý kiến thôi.", 88),
    ("Mình muốn biết tăng lên 100 BPM sẽ nghe thế nào?", 88),
    ("Mình sợ tăng lên 100 BPM sẽ nhanh quá.", 88),
    ("Theo bạn nên tăng lên 100 BPM không?", 88),
    ("Mình đang phân vân có nên tăng lên 100 BPM không?", 88),
    ("Giữ nguyên 88 BPM, mình chỉ hỏi tăng lên 100 BPM có bị nhanh quá không?", 88),
    ("Tăng thêm 5 BPM", 93),
], ids=["fit", "fast", "think", "consider", "preview", "afraid",
        "opinion", "unsure", "preserve", "explicit"])
def test_edit_requires_intent(http, flags, text, expected):
    first = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    assert first["conversation"]["composition"]["tempo"] == 88
    reply = ask(http, text, first)
    assert reply["conversation"]["composition"]["tempo"] == expected, text


@pytest.mark.parametrize("text,sid", [
    ("Làm cách nào để rút ngắn nốt trong Piano roll?", "fl-edit"),
    ("Cách thêm một pattern mới trong Channel Rack?", "fl-pattern"),
    ("Fruity Limiter dùng để chặn peak trên master như thế nào?", "fl-limiter"),
    ("Tôi muốn tăng dần âm lượng của hi-hat bằng velocity, làm thế nào?", "fl-velocity"),
    ("Hi-hat của mình quá chói, nên xử lý EQ thế nào?", "fl-peq2"),
], ids=["length", "pattern", "limit", "velocity", "eq"])
def test_operation_before_object(http, flags, text, sid):
    reply = ask(http, text)
    ids = [s["id"].split(":")[0] for s in reply["sources"]]
    assert ids and ids[0] == sid, (text, ids, reply["next_action"])
