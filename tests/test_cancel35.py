import asyncio
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import socket
from threading import Event
from unittest.mock import MagicMock, patch
import pytest

pytest.importorskip("fastapi")
from coach.tutor import LocalOllama
from api import coaching
from api.mix_coach import Question


def test_interrupt_pending_reply_and_reject_retry() -> None:
    first,second=LocalOllama(),LocalOllama()
    ready=Event()
    client,server=socket.socketpair()
    client.settimeout(2)
    conn=MagicMock()
    conn.sock=client
    conn.request.side_effect=lambda *_args,**_kwargs: ready.set()
    server.settimeout(2)
    with client,server,patch("coach.tutor.HTTPConnection",return_value=conn) as factory,ThreadPoolExecutor() as pool:
        running=pool.submit(first._post,"/api/chat",{})
        assert ready.wait(2)
        first.cancel()
        assert server.recv(1)==b""
        with pytest.raises(InterruptedError):
            running.result(timeout=2)
        with pytest.raises(InterruptedError):
            first._post("/api/chat",{})
        conn.getresponse.assert_not_called()
        assert factory.call_count==1
        assert not second.cancelled


def test_disconnect_cancels_only_inflight_local_request(monkeypatch: pytest.MonkeyPatch) -> None:
    from api.main import cancellable_coach
    started=Event()
    ended=Event()
    def block(*args,client: LocalOllama) -> None:
        started.set()
        assert ended.wait(timeout=2)
        assert client.cancelled
    monkeypatch.setattr(coaching,"coach",block)
    real=LocalOllama.cancel
    def cancel(self: LocalOllama) -> None:
        real(self)
        ended.set()
    monkeypatch.setattr(LocalOllama,"cancel",cancel)
    class Disconnected:
        async def receive(self) -> dict:
            assert await asyncio.to_thread(started.wait, 2)
            return {"type":"http.disconnect"}
    asyncio.run(cancellable_coach(Disconnected(),Question(question="test",local=True),b"",b"",0,None))
    assert ended.is_set()

def test_disconnect_through_fastapi_middleware(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A real ASGI receive can yield once before returning a disconnect."""
    from urllib.parse import quote
    from api.main import create_app
    from api.mix_coach import Advice, clarify
    started=Event()
    cancelled=Event()
    def block(*args,client: LocalOllama) -> Advice:
        started.set()
        assert cancelled.wait(2), "disconnect lost by middleware"
        assert client.cancelled
        return clarify("Đã hủy.","Thử lại.")
    monkeypatch.setattr(coaching,"coach",block)
    original=LocalOllama.cancel
    def cancel(self: LocalOllama) -> None:
        original(self)
        cancelled.set()
    monkeypatch.setattr(LocalOllama,"cancel",cancel)
    async def simulate() -> None:
        app=create_app(tmp_path/"test.sqlite3")
        question=quote(Question(question="EQ là gì",local=True).model_dump_json()).encode()
        scope=dict(type="http",method="POST",path="/api/v1/mix-coach",query_string=b"size=0",
                   headers=[(b"host",b"127.0.0.1"),(b"content-length",b"0"),
                            (b"x-classroom",b"1"),(b"x-question",question)])
        first=True
        async def receive() -> dict:
            nonlocal first
            if first:
                first=False
                return {"type":"http.request","body":b"","more_body":False}
            await asyncio.sleep(.01)
            while not started.is_set():
                await asyncio.sleep(.01)
            return {"type":"http.disconnect"}
        async def send(message: dict) -> None:
            pass
        await asyncio.wait_for(app(scope,receive,send),timeout=4)
    asyncio.run(simulate())
    assert started.is_set() and cancelled.is_set()
