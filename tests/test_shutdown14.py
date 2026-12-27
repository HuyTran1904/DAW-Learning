import asyncio
import socket

from types import ModuleType

import pytest
import uvicorn
from api import e2e, preview


class Drop(asyncio.Protocol):
    def connection_made(self, transport: asyncio.BaseTransport) -> None:
        transport.close()


async def shutdown() -> None:
    loop = asyncio.get_running_loop()
    problems = []
    loop.set_exception_handler(lambda _loop, ctx: problems.append(ctx))
    for _ in range(16):
        server = await loop.create_server(Drop, "127.0.0.1", 0)
        with socket.create_connection(server.sockets[0].getsockname(), timeout=1) as client:
            client.sendall(b"GET / HTTP/1.0\r\n\r\n")
            loop.call_soon(server.close)
            await asyncio.sleep(.01)
        await server.wait_closed()
    assert not problems, [(c["message"],type(c.get("exception"))) for c in problems[:2]]


@pytest.mark.parametrize("launcher",[e2e,preview])
def test_shutdown_during_accept(launcher: ModuleType) -> None:
    factory=uvicorn.Config("api.main:create_app",loop=launcher.SERVER_LOOP).get_loop_factory()
    with asyncio.Runner(loop_factory=factory) as runner:
        runner.run(shutdown())
