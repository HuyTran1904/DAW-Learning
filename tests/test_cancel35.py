import asyncio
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
        async def is_disconnected(self) -> bool:
            return started.is_set()
    asyncio.run(cancellable_coach(Disconnected(),Question(question="test",local=True),b"",b"",0,None))
    assert ended.is_set()
