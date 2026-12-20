import json
from pathlib import Path
import pytest

pytest.importorskip("fastapi")
from api.coaching import Question,coach,LocalOllama


@pytest.mark.parametrize("choice", ["fl-verb2", "invented", "100 dB"])
def test_plan_verified(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, choice: str) -> None:
    monkeypatch.setattr(LocalOllama,"_require_local",lambda *_:None)
    def post(self: LocalOllama, path: str, body: dict) -> dict:
        assert "https:" not in str(body) and path=="/api/chat"
        packet=json.loads(body["messages"][1]["content"])
        assert set(packet["evidence"])=={"fl-delay3","fl-verb2"}
        assert packet["goal"]=="nghe vang"
        return {"message":{"content":json.dumps(dict(first=choice,explain="technical",practice="avoid"))}}
    monkeypatch.setattr(LocalOllama,"_post",post)
    r=coach(Question(question="So sánh Fruity Delay 3 và Fruity Reeverb 2",local=True,goal="nghe vang"),root=tmp_path)
    if choice=="fl-verb2":
        assert r.model_id and len(r.sources)==2 and r.sources[0].id.startswith(choice+":")
        assert "DIFF" in r.explanation and "Tempo Sync" in r.explanation
        assert "Lỗi dễ gặp" in r.practice
    else:
        assert choice not in r.model_dump_json() and not r.model_id and len(r.sources)==1
