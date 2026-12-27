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
        top=engine.rank(query,dense)
        scoped=engine.rank(query,dense,uid[:3])
        output.append(dict(scoped_hit=uid in scoped,scoped=" ".join(scoped),id=uid,skill=n["skill"],goal=n["goal"],has_record=True,
            practice=bool(n["action"] and n["check"]),local_source=n["source"],internal_review=True,
            external_review="NOT RUN",share=False,query=query,top3=" ".join(top),
            module_hit=any(x[:3]==uid[:3] for x in top),hit=uid in top,rank=top.index(uid)+1 if uid in top else 0,generation=key))
    return output


def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--dense",type=Path)
    args=parser.parse_args()
    rows=evaluate(args.dense)
    path=Path("docs/v13")/("coverage-dense.csv" if args.dense else "coverage-by-lesson.csv")
    with path.open("w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    hit=sum(r["hit"] for r in rows)
    print("scoped",sum(r["scoped_hit"] for r in rows),path,hit,len(rows),sum(r["rank"]==1 for r in rows),"module",sum(r["module_hit"] for r in rows))
    return int(hit<.9*len(rows))


if __name__=="__main__":
    raise SystemExit(main())
