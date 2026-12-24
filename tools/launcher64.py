"""Launch the installed Windows entrypoint with an isolated library and no browser UI."""
from pathlib import Path
import os
import socket
import subprocess
import time


def main() -> None:
    folder=Path(os.environ["DAW_RUN"]).resolve()
    launch()
    if folder.parent.name in ("7.0","8.0"):
        launch("-restart")
        print("Restart and occupied port checked")


def launch(suffix:str="") -> None:
    folder=Path(os.environ["DAW_RUN"]).resolve()
    if (folder.parent not in {Path(".local-grading/road40",v).resolve() for v in ("6.4","7.0","8.0")} or os.environ.get("DAW_OPEN_BROWSER")!="0"
            or Path(os.environ["DAW_LIBRARY"]).resolve()!=folder/"library.sqlite3"):
        raise PermissionError("fresh road40 PC run required")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",8765))
    with (folder/("launcher"+suffix+".log")).open("xb") as log:
        child=subprocess.Popen(["cmd.exe","/d","/c","start-v2.cmd"],stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(300):
                if child.poll() is not None:
                    raise RuntimeError("entrypoint exited")
                if (folder/("launcher"+suffix+".log")).read_bytes().count(b"http://127.0.0.1:8765")>=2:
                    break
                time.sleep(.1)
            else:
                raise TimeoutError("entrypoint did not start")
            if suffix:
                collision=subprocess.run(["cmd.exe","/d","/c","start-v2.cmd"],stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT,timeout=20)
                if collision.returncode!=1 or "Không mở được cổng 8765".encode() not in collision.stdout:
                    raise RuntimeError("unexpected port handling")
            subprocess.run(["node","preview40.cjs","http://127.0.0.1:8765"],cwd="frontend",check=True,timeout=120)
        finally:
            if child.poll() is None:
                subprocess.run(["taskkill.exe","/pid",str(child.pid),"/t","/f"],check=True)
                child.wait(timeout=10)
    with socket.socket() as sock:
        if sock.connect_ex(("127.0.0.1",8765))==0:
            raise RuntimeError("port still occupied")


if __name__=="__main__":
    main()
