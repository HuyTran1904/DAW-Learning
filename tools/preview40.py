"""Open a disposable preview on a free loopback port, then close only this child."""
import os
from pathlib import Path
from subprocess import Popen, PIPE, run
import sys
from urllib.parse import urlparse


def main() -> int:
    folder=Path(os.environ["DAW_RUN"]).resolve()
    library=Path(os.environ["DAW_LIBRARY"]).resolve()
    regular=folder.is_relative_to(Path(".local-grading/road40").resolve())
    clean=(Path.cwd()==folder/"clean" and folder.parent.parent.name=="road40"
           and folder.parent.parent.parent.name==".local-grading")
    if library.parent!=folder or library.exists() or not (regular or clean):
        raise ValueError("use tools.road40 with a fresh library")
    launch="from api.preview import run,Path; import os; run(Path(os.environ['DAW_LIBRARY']),0)"
    with Popen([sys.executable,"-u","-c",launch],text=True,stdout=PIPE) as server:
        try:
            assert server.stdout is not None
            url=server.stdout.readline().strip()
            if urlparse(url).hostname != "127.0.0.1":
                raise RuntimeError("preview did not start")
            print(url,flush=True)
            return run(["node","preview40.cjs",url],cwd="frontend",timeout=120).returncode
        finally:
            server.terminate()
            server.wait(timeout=10)


if __name__=="__main__":
    raise SystemExit(main())
