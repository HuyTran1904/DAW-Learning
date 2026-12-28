"""Run from a disposable PC15 install. Never touch the default profile."""
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import time

import httpx


def notebook(old:Path,kit:Path,folder:Path) -> None:
    def check(root:Path,name:str,action:str) -> dict:
        body="""from api.memory13 import Command13,execute
from pathlib import Path
import sys
cmd=Command13(owner="c"*64,action=sys.argv[2])
print(execute(Path(sys.argv[1]),cmd).book.model_dump_json())
"""
        return json.loads(subprocess.check_output([kit/".venv/Scripts/python.exe","-c",body,folder/name,action],cwd=root))
    book=check(old,"before","start")
    assert book["saving"] and not book["personalize"]
    backup=folder/"before.practice13.sqlite3"
    data=backup.read_bytes()
    upgraded=folder/"copy.practice13.sqlite3"
    shutil.copyfile(backup,upgraded)
    assert check(kit,"copy","read")==book
    shutil.copyfile(upgraded,folder/"rollback.practice13.sqlite3")
    assert check(old,"rollback","read")==book and backup.read_bytes()==data
    print(old.name, "->",json.loads((kit/"pc15.json").read_bytes())["version"],"->",old.name,"schema 2, book unchanged",flush=True)


def free(port:int) -> bool:
    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1",port))
            return True
        except OSError:
            return False


def launch(kit:Path,folder:Path) -> None:
    port=8765
    os.environ.update(DAW_OPEN_BROWSER="0",DAW_LIBRARY=str(folder/"isolated.sqlite3"))
    for i in range(2):
        if not free(port):
            raise RuntimeError("Port in use. Existing app unchanged.")
        with (folder/f"start{i}.log").open("xb") as log:
            child=subprocess.Popen(["cmd.exe","/d","/c","start-v2.cmd"],cwd=kit,stdin=subprocess.DEVNULL,
                stdout=log,stderr=log,creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            try:
                with httpx.Client(base_url=f"http://127.0.0.1:{port}",trust_env=False,headers={"x-classroom":"1"}) as c:
                    deadline=time.monotonic()+60
                    while True:
                        if child.poll() is not None or time.monotonic()>deadline:
                            raise RuntimeError("Launcher did not start")
                        try:
                            assert c.get("/api/v1/health").json()=={"schema":1}
                            break
                        except httpx.ConnectError:
                            time.sleep(.25)
                    assert c.get("/today").content==(kit/"frontend/dist/index.html").read_bytes()
                    state=c.get("/api/v1/teacher15").raise_for_status().json()
                    assert not state["active"] and not state["configured"] and state["scope"]=="daily"
                    target="/api/v1/starter"
                    view=c.get(target).raise_for_status().json()
                    if not i:
                        view["profile"].update(checked=["rack"],reflection="Lần thử PC")
                        saved=c.put(target,json={k:view[k] for k in ("version","profile")}).raise_for_status().json()
                    else:
                        assert view==saved
                    print("start-v2.cmd",i+1,"health, today, local settings and starter",flush=True)
            finally:
                if child.poll() is None:
                    try:
                        child.send_signal(signal.CTRL_BREAK_EVENT)
                        child.wait(timeout=9)
                    except (OSError,subprocess.TimeoutExpired):
                        if child.poll() is None:
                            subprocess.run(["taskkill.exe","/PID",str(child.pid),"/T","/F"],check=True)
                        child.wait(timeout=10)
                assert free(port)


if __name__=="__main__":
    if os.getenv("GEMINI_API_KEY") or os.getenv("DAW_DISABLE_LOCAL_MODEL")!="1" or os.name!="nt":
        raise SystemExit("Windows offline only")
    folder=Path(os.environ["DAW_RUN"]).resolve()
    base=Path(__file__).resolve().parents[1]/".local-grading"
    root=base/("v151" if folder.parent==base/"v151" else "v15")
    kit=Path(sys.argv[1]).resolve()
    assert folder.parent==root and kit.is_relative_to(root) and (kit/"pc15.json").is_file()
    assert not (folder/"before.practice13.sqlite3").exists() and not (folder/"isolated.sqlite3").exists()
    notebook(root/("source15" if root.name=="v151" else "source14"),kit,folder)
    launch(kit,folder)
