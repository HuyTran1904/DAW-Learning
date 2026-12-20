"""Evaluate the locked editorial pack without saving queries or generated personal data."""
import argparse
import json
from pathlib import Path
import statistics
from time import perf_counter
from tempfile import TemporaryDirectory

from api.coaching import coach
from api.mix_coach import Question
from coach.collect import ROOT, save
from coach.review import exclusive
from coach.knowledge import build
from tools.coach_kb import evaluate


def run(split: str, local: bool=False, output: Path=ROOT) -> dict:
    pack=json.loads(Path("tests/coach_"+split+".json").read_text("utf8"))
    suffix=split+("-model" if local else "-offline")
    report=output/(suffix+".json")
    exclusive(report,{"status":"starting"})
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        version=build(root)
        result={"index":version,"retrieval":evaluate(split,root),"answers":[]}
        times=[]
        for i,row in enumerate(pack,1):
            t=perf_counter()
            r=coach(Question(question=row["question"],local=local),root=root)
            ms=(perf_counter()-t)*1000
            if row["scope"]=="source":
                times.append(ms)
            expected=str(row["source"])+":"+str(row["section"])
            refs=[s.id for s in r.sources]
            found=expected in refs
            ok=(found if row["scope"]=="source" else r.scope=="missing" and not r.sources and not r.observations)
            result["answers"].append({"case":i,"scope":row["scope"],"ok":ok,"refs":refs,
                "ms":round(ms,2),"model":r.model_id,"summary":r.summary,"action":r.next_action,"reflection":r.reflection,
                "primary":bool(refs) and refs[0]==expected,"missing":r.missing_inputs})
            save(report,result)
        result["latency"]={"first_ms":times[0],"warm_median":statistics.median(times[1:]),
            "warm_p95":sorted(times[1:])[int(.95*(len(times)-1))]}
        save(report,result)
    return result


def passed(report: dict) -> bool:
    answers=report["answers"]
    return bool(answers) and all(row["ok"] is True for row in answers)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--split",choices=["test","validation","holdout","blind"],required=True)
    parser.add_argument("--local",action="store_true")
    parser.add_argument("--output",type=Path,default=ROOT)
    args=parser.parse_args()
    report=run(args.split,args.local,args.output)
    print(report["latency"])
    for scope in ["source","outside","missing"]:
        cases=[a for a in report["answers"] if a["scope"]==scope]
        print(scope,len(cases),sum(a["ok"] for a in cases),"model",sum(bool(a["model"]) for a in cases),
              "errors",[a["case"] for a in cases if not a["ok"]])
    raise SystemExit(0 if passed(report) else 1)
