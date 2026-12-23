from pathlib import Path
import socket

import pytest
from api import coaching
from api.mix_coach import Question
from coach import hybrid, runtime40


def test_low_memory_is_lexical_and_no_network(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runtime40,"memory",lambda:(4096,192))
    monkeypatch.setenv("DAW_RETRIEVAL","rerank")
    monkeypatch.setenv("DAW_MINILM",str(tmp_path))
    monkeypatch.setattr(socket.socket,"connect",lambda *args:pytest.fail("network"))
    monkeypatch.setattr(hybrid,"compare",lambda *args,**kw:pytest.fail("dense"))
    question=Question(question="MIDI input không kêu",local=True,rerank=True)
    result=coaching.coach(question,root=tmp_path)
    assert "RAM" in result.fallback
    assert result.retrieval=="FTS5" and result.sources and not result.model_id
    assert runtime40.current.get() is None
    rollback=coaching.coach(question.model_copy(update={"local":False,"rerank":False}),root=tmp_path)
    assert rollback.sources==result.sources and not rollback.fallback


def test_missing_minilm_and_failed_ollama(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DAW_MINILM",raising=False)
    monkeypatch.setattr(runtime40,"memory",lambda:(4096,2048))
    def failed(*args: object) -> None:
        raise TimeoutError()
    monkeypatch.setattr(coaching.LocalOllama,"_require_local",failed)
    result=coaching.coach(Question(question="Fruity Delay 3 hoạt động thế nào?",local=True,rerank=True),root=tmp_path)
    assert result.sources and result.retrieval=="FTS5" and not result.model_id
    assert "Ollama" in result.fallback and "MiniLM" in result.fallback


def test_protect_private_path(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(hybrid,"compare",lambda *a,**k:pytest.fail("private"))
    monkeypatch.setenv("DAW_MINILM",str(tmp_path))
    monkeypatch.setattr(socket.socket,"connect",lambda *a:pytest.fail("network"))
    result=coaching.coach(Question(question="Dùng Fruity Delay 3",goal="D:/private.wav",local=True,rerank=True),root=tmp_path)
    assert not result.model_id and "private.wav" not in result.model_dump_json()

@pytest.mark.parametrize("text",["em chưa biết gì","mình mới học, nên bắt đầu từ đâu?","Tôi chưa từng làm nhạc"])
def test_beginner_can_open_a_project(text: str,tmp_path: Path) -> None:
    answer=coaching.coach(Question(question=text,daw="FL Studio"),root=tmp_path)
    assert answer.sources and "Làm bài nhạc đầu tiên" in answer.next_action
    assert not answer.model_id
    assert not coaching.studio_task("Em chưa biết gì về compressor",daw="FL Studio")
