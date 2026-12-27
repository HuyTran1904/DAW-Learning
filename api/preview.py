"""Start only on 127.0.0.1, with an isolated library by default."""
from pathlib import Path
import os
from tempfile import TemporaryDirectory
import sys
import socket
import sqlite3
from coach import knowledge
import threading
import time
import webbrowser
from uuid import UUID

import uvicorn

from .server_loop import SERVER_LOOP
from .main import BUILD, create_app


def run(path: Path, port: int, *, launch: bool = False) -> None:
    if not (BUILD/"index.html").is_file():
        raise SystemExit("Chưa có giao diện. Chạy npm run build trong frontend.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", port))
        except OSError as exc:
            raise SystemExit(f"Không mở được cổng {port}. Kiểm tra phiên đang chạy.") from exc
        try:
            knowledge.prepare()
        except (OSError, sqlite3.Error, ValueError, KeyError, TypeError):
            print("Không cập nhật được kho Coach. Kiểm tra lại với tools.coach_kb validate.",flush=True)
        server=uvicorn.Server(uvicorn.Config(create_app(path),host="127.0.0.1",port=port,access_log=False,loop=SERVER_LOOP))
        url=f"http://127.0.0.1:{sock.getsockname()[1]}/today"
        def open_browser() -> None:
            while not server.started and not server.should_exit:
                time.sleep(.05)
            if server.started:
                print(url,flush=True)
                if launch:
                    webbrowser.open(url)

        threading.Thread(target=open_browser,daemon=True).start()
        server.run(sockets=[sock])


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        with TemporaryDirectory(prefix="daw-e2e-") as root:
            run(Path(root) / "test.sqlite3", 4173)
    else:
        database=Path(os.getenv("DAW_LIBRARY", ".local-grading/v2/preview.sqlite3")).resolve()
        if len(sys.argv)==3 and sys.argv[1]=="--copy":
            database=database.with_name("recovered-"+UUID(sys.argv[2]).hex+".sqlite3")
            if not database.is_file():
                raise SystemExit("Missing recovery copy")
        elif len(sys.argv)>1:
            raise SystemExit("Usage: start-v2.cmd [--copy ID]")
        run(database,8765,launch=os.environ.get("DAW_OPEN_BROWSER")=="1")
