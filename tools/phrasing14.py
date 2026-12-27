"""Development-only alternate phrasings over the ASGI boundary."""
import json
import os
import random
import statistics
import time
from pathlib import Path
from urllib.parse import quote

from fastapi.testclient import TestClient

from api.main import create_app
from coach import knowledge as kb


def run() -> None:
    folder=Path(os.environ["DAW_RUN"])
    if os.getenv("GEMINI_API_KEY"):
        raise ValueError("offline child only")
    cases=Path(__file__).with_suffix(".txt").read_text("utf8").splitlines()
    assert len(set(cases))==100
    random.Random(1403).shuffle(cases)
    kb.build(kb.DEFAULT)
    with TestClient(create_app(folder/"phrases.sqlite3"),base_url="http://127.0.0.1",
                    headers={"x-classroom":"1"}) as client:
        for mode in ["00","10","01","11"]:
            os.environ.update(DAW_GRAPH12=mode[0],DAW_AGENT12=mode[1])
            rows=[]
            for line in cases:
                chapter,action,prompt=line.split("|")
                q=dict(question=prompt,daw="FL Studio",guided=True,rerank=False)
                start=time.perf_counter()
                r=client.post("/api/v1/mix-coach?size=0",headers={"x-question":quote(json.dumps(q))})
                r.raise_for_status()
                data=r.json()
                ids=[s["id"].split(":")[0] for s in data["sources"]]
                found=ids.index("fl-"+chapter)+1 if "fl-"+chapter in ids else 0
                answer=data["next_action"]
                ok=bool(found==1 and action in answer and data["verify"] and data["limitations"])
                rows.append(dict(prompt=prompt,ok=ok,rank=found,ids=ids,action=answer,
                    steps=len(data["trace12"]),missing=data["scope"]=="missing",
                    ms=round((time.perf_counter()-start)*1000,2)))
            (folder/(mode+".json")).write_text(json.dumps(rows,ensure_ascii=False,indent=2),"utf8")
            print(mode,sum(r["ok"] for r in rows),sum(r["rank"]==1 for r in rows),
                sum(1<=r["rank"]<=3 for r in rows),statistics.mean(1/r["rank"] if 0<r["rank"]<=5 else 0 for r in rows),
                sum(r["missing"] for r in rows),sorted(r["ms"] for r in rows)[94],flush=True)


if __name__=="__main__":
    run()
