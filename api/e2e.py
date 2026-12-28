"""Playwright child with a private socket and shutdown on parent disconnect."""
from pathlib import Path
import socket
import sys
import threading
import time

import uvicorn

from .server_loop import SERVER_LOOP
from .main import create_app


def main() -> None:
    root = Path(sys.argv[1]).resolve()
    if not root.name.startswith("daw-react-"):
        raise ValueError("test directory required")
    with socket.socket() as sock:
        if sys.platform.startswith("linux"):
            # Allow immediate rebind after accepted connections enter TIME_WAIT.
            # The parent still waits for this process to exit before restarting.
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", int(sys.argv[2])))
        app=create_app(root/"test.sqlite3")
        if sys.argv[3:]==["--mock-teacher"]:
            import httpx
            from tools.live15 import rehearsal
            app.state.mock15=httpx.MockTransport(rehearsal)
        server = uvicorn.Server(uvicorn.Config(app, log_level="error", loop=SERVER_LOOP))

        def monitor() -> None:
            while not server.started:
                time.sleep(.01)
            print(sock.getsockname()[1], flush=True)
            sys.stdin.read()
            server.should_exit = True

        threading.Thread(target=monitor, daemon=True).start()
        server.run(sockets=[sock])


if __name__ == "__main__":
    main()
