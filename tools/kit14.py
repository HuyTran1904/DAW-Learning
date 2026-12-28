"""Run a disposable HTTP recovery drill inside a fresh local kit."""
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import os
import subprocess
import sys
from typing import Iterator
from urllib.parse import quote

import httpx

SERVER="""
import threading,sys
import uvicorn
from pathlib import Path
from coach import knowledge
from api.main import create_app
from api.preview import SERVER_LOOP
import socket
knowledge.prepare()
with socket.socket() as sock:
    sock.bind(("127.0.0.1",0))
    server=uvicorn.Server(uvicorn.Config(create_app(Path(sys.argv[1])),log_level="warning",access_log=False,loop=SERVER_LOOP))
    def close():
        import time
        while not server.started:
            time.sleep(.05)
        print(sock.getsockname()[1],flush=True)
        sys.stdin.readline()
        server.should_exit=True
    threading.Thread(target=close,daemon=True).start()
    server.run(sockets=[sock])
"""


@contextmanager
def boot(root:Path,db:Path)->Iterator[httpx.Client]:
    env={k:v for k,v in os.environ.items() if k not in (
        "GEMINI_API_KEY","DAW_LIVE13","DAW_LIVE14","DAW_GEMINI_LIVE","PYTHONPATH")}
    env.update(DAW_LIBRARY=str(db),DAW_DISABLE_LOCAL_MODEL="1",DAW_OPEN_BROWSER="0",
               DAW_KB=str(db.parent/"kb"),DAW_RETRIEVAL="fts",DAW_GRAPH12="0",DAW_AGENT12="0")
    with subprocess.Popen([root/".venv/Scripts/python.exe","-u","-c",SERVER,str(db)],cwd=root,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env=env) as child:
        try:
            port=int(child.stdout.readline())
            with httpx.Client(base_url=f"http://127.0.0.1:{port}",trust_env=False,
                              headers={"x-classroom":"1"},timeout=15) as c:
                assert c.get("/api/v1/health").json()=={"schema":1}
                assert c.get("/today").content==(root/"frontend/dist/index.html").read_bytes()
                assert c.get("/api/v1/coach-settings").json()["provider"]=="offline"
                yield c
        finally:
            child.communicate("\n",timeout=20)
        assert child.returncode==0


def drill(root:Path,folder:Path)->None:
    root=root.resolve()
    assert root.is_relative_to(folder.parent.resolve())
    current=(root/"pc15.json").is_file()
    manifest=json.loads((root/("pc15.json" if current else "pc14.json")).read_bytes())
    assert manifest["version"] in ({"15.0-pc","15.0.1-pc"} if current else {"14.0-pc-offline"})
    for name,digest in manifest["sha256"].items():
        assert (root/name).resolve().is_relative_to(root)
        assert sha256((root/name).read_bytes()).hexdigest()==digest,name
    assert len(list((root/"coach/depth91").glob("*.json")))==350
    db=folder/"lớp thử.sqlite3"
    assert not db.exists()
    url="/api/v1/starter"
    with boot(root,db) as c:
        before=c.get(url).json()
        before["profile"].update(target="bass_808",checked=["rack"],reflection="Nghe lại ô đầu")
        saved=c.put(url,json={k:before[k] for k in ("version","profile")}).raise_for_status().json()
        assert saved["profile"]["checked"]==["rack"]
        q=dict(question="Làm sao hiện nốt kênh khác trong Piano roll?",daw="FL Studio",guided=True)
        answer=c.post("/api/v1/mix-coach?size=0",headers={"x-question":quote(json.dumps(q))}).raise_for_status().json()
        assert answer["sources"][0]["id"].startswith("fl-ghost:") and "Alt+V" in answer["next_action"]
        print("startup, save, local FL source",answer["index_version"],flush=True)
    with boot(root,db) as c:
        assert c.get(url).json()==saved
        blob=c.post("/api/v1/backup").raise_for_status().content
        title=c.post("/api/v1/recover",content=blob).raise_for_status().json()
        copy=c.post("/api/v1/recover",params={"confirm":title["digest"]},content=blob).raise_for_status().json()
        updated=json.loads(json.dumps(saved))
        updated["profile"]["reflection"]="Bản sau khi sao lưu"
        c.put(url,json={k:updated[k] for k in ("version","profile")}).raise_for_status()
    with boot(root,folder/("recovered-"+copy["identifier"]+".sqlite3")) as c:
        assert c.get(url).json()==saved
    with boot(root,db) as c:
        assert c.get(url).json()["profile"]["reflection"]==updated["profile"]["reflection"]
    print("four starts, persistence, backup, restore, original intact")


if __name__=="__main__":
    drill(Path(sys.argv[1]),Path(os.environ["DAW_RUN"]))
