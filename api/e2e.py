"""Playwright child with a private socket and shutdown on parent disconnect."""
from pathlib import Path
import os
import shutil
import json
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
        # Copy only the runner's new FTS files. Each private app verifies its
        # own generation, including on restart. Never point it at a shared DB.
        started=time.monotonic()
        seed=os.getenv("DAW_PC_INDEX")
        if seed:
            from coach import knowledge as kb
            source=Path(seed).resolve()
            if (source.parent!=Path(os.environ["DAW_RUN"]).resolve() or source.name!="fresh-index"
                    or kb.DEFAULT.resolve()!=root/"index"):
                raise RuntimeError("unexpected test index")
            if not kb.DEFAULT.exists():
                version=kb.active(source)
                kb.verify(source,version)
                kb.DEFAULT.mkdir()
                for file in ("state.json",version+".json",version+".sqlite3"):
                    shutil.copyfile(source/file,kb.DEFAULT/file)
            kb.verify(kb.DEFAULT,kb.active(kb.DEFAULT))
        # Keep long PC runs on one build, even if the developer rebuilds dist.
        if os.getenv("DAW_PC_ISOLATED_BUILD") == "1":
            from . import main as application
            run = Path(os.environ["DAW_RUN"]).resolve()
            build = (run / "pc-dist").resolve()
            if (build.parent != run or build.name != "pc-dist"
                    or not (build / "index.html").is_file() or not (build / "assets").is_dir()):
                raise RuntimeError("missing private PC build")
            application.BUILD = build
        prepared=time.monotonic()
        app=create_app(root/"test.sqlite3")
        if sys.argv[3:4]==["--mock-teacher"]:
            import httpx
            from tools.live15 import rehearsal
            fault=sys.argv[4] if len(sys.argv)>4 else ""
            if fault not in ("","usage","scope","repeat"):
                raise ValueError("unknown test fixture")
            # Each private browser server owns its synthetic turn. The real
            # validator, local fallback and UI all run without route stubs.
            initial=""
            def simulate(req:httpx.Request) -> httpx.Response:
                nonlocal initial
                reply=rehearsal(req)
                if not fault:
                    return reply
                doc=reply.json()
                part=doc["candidates"][0]["content"]["parts"][0]
                lesson=json.loads(part["text"])
                if fault=="usage":
                    doc.pop("usageMetadata")
                elif fault=="scope":
                    lesson["exercise"]="Thử nghe tiếng đàn mới ở cùng mốc."
                elif initial:
                    lesson["exercise"]=initial
                else:
                    initial=lesson["exercise"]
                part["text"]=json.dumps(lesson)
                return httpx.Response(200,json=doc)
            app.state.mock15=httpx.MockTransport(simulate)
        server = uvicorn.Server(uvicorn.Config(app, log_level="error", loop=SERVER_LOOP))

        def monitor() -> None:
            while not server.started:
                time.sleep(.01)
            if not os.getenv("DAW_PC_TIMING"):
                print(sock.getsockname()[1],flush=True)
            else:
                print(json.dumps(dict(port=sock.getsockname()[1],indexMs=round((prepared-started)*1000,2),
                                  appMs=round((time.monotonic()-prepared)*1000,2))),flush=True)
            sys.stdin.read()
            server.should_exit = True

        threading.Thread(target=monitor, daemon=True).start()
        server.run(sockets=[sock])


if __name__ == "__main__":
    main()
