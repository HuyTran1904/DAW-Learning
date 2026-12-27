"""Internal retrieval proxy using withheld course prompts, not a student benchmark."""
import argparse
import csv
import json
from pathlib import Path
import re

from coach import course13 as c,knowledge as kb


def evaluate(dense: Path|None) -> list[dict]:
    key=c.install(kb.DEFAULT)
    engine=c.index(c.read(kb.DEFAULT,key))
    output=[]
    for uid,n in engine.nodes.items():
        r=json.loads((c.graph.DATA/(uid+".json")).read_bytes())
        # Prediction questions and symptom labels are withheld from FTS/vectors.
        query=r["problems"][0]["sign"]+". "+r["predict"]
        query=re.sub(r"[ZFPIRA]\d\d\.\d\d","bài trước",query,flags=re.I)
        query=re.sub(re.escape(n["goal"]),"việc này",query,flags=re.I)
        ranking=engine.rank(query,dense,limit=5)
        top=ranking[:3]
        scoped=engine.rank(query,dense,uid[:3])
        output.append(dict(rr5=1/(ranking.index(uid)+1) if uid in ranking else 0,scoped_hit=uid in scoped,scoped=" ".join(scoped),id=uid,skill=n["skill"],goal=n["goal"],has_record=True,
            practice=bool(n["action"] and n["check"]),local_source=n["source"],internal_review=True,
            external_review="NOT RUN",share=False,query=query,top3=" ".join(top),
            module_hit=any(x[:3]==uid[:3] for x in top),hit=uid in top,rank=top.index(uid)+1 if uid in top else 0,generation=key))
    return output


def verify_api(rows: list[dict], dense: Path|None, output: Path) -> bool:
    """Replay every unscoped query through the read-only lesson route."""
    import os
    from tempfile import TemporaryDirectory
    from time import monotonic
    from unittest.mock import patch
    from fastapi.testclient import TestClient
    from api.main import create_app

    report={}
    with TemporaryDirectory() as folder:
        env=dict(DAW_RETRIEVAL="rerank" if dense else "fts",DAW_MINILM=str(dense or ""),
                 GEMINI_API_KEY="",DAW_GEMINI_LIVE="",DAW_DISABLE_LOCAL_MODEL="1")
        with patch.dict(os.environ,env),TestClient(create_app(Path(folder)/"audit.db"),
                base_url="http://127.0.0.1",headers={"x-classroom":"1"}) as http:
            for flags in ("00","01","10","11"):
                wrong=[]
                hits=0
                started=monotonic()
                with patch.dict(os.environ,DAW_GRAPH12=flags[0],DAW_AGENT12=flags[1]):
                    for row in rows:
                        response=http.post("/api/v1/self/practice",json={"question":row["query"]})
                        response.raise_for_status()
                        data=response.json()
                        top=[r["id"] for r in data]
                        expected=row["top3"].split() if flags[0]=="1" else []
                        hits+=row["id"] in top
                        if top!=expected or any(r["generation"]!=row["generation"] or not
                                (r["action"] and r["check"] and r["limitation"]) for r in data):
                            wrong.append(row["id"])
                report[flags]=dict(count=len(rows),hit=hits,different=wrong,seconds=round(monotonic()-started,2))
                print(flags,report[flags],flush=True)
    output.write_text(json.dumps(dict(generation=rows[0]["generation"],dense=bool(dense),flags=report),
                                indent=2)+"\n",encoding="utf8")
    return not any(v["different"] for v in report.values())


def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--dense",type=Path)
    parser.add_argument("--api",action="store_true",help="Compare HTTP results for all four feature flag pairs")
    parser.add_argument("--output",type=Path,default=Path("docs/v13"))
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    rows=evaluate(args.dense)
    path=args.output/("coverage-dense.csv" if args.dense else "coverage-by-lesson.csv")
    with path.open("w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    hit=sum(r["hit"] for r in rows)
    print("scoped",sum(r["scoped_hit"] for r in rows),path,hit,len(rows),sum(r["rank"]==1 for r in rows),"module",sum(r["module_hit"] for r in rows))
    if args.api and not verify_api(rows,args.dense,path.with_suffix(".json")):
        return 2
    return int(hit<.9*len(rows))


if __name__=="__main__":
    raise SystemExit(main())
