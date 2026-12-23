"""Isolated PC acceptance runs. Use python -m tools.road40 VERSION LABEL GROUPS [cases ...]."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter, strftime
from uuid import uuid4


def main(version: str, label: str, groups: str, *cases: str) -> int:
    root = Path(__file__).resolve().parents[1]
    run = root / ".local-grading" / "road40" / version / (strftime("%Y%m%d-%H%M%S-")+uuid4().hex[:6]+"-"+label)
    run.mkdir(parents=True)
    print(run, flush=True)
    for name in ("tmp","pc"):
        (run/name).mkdir()
    env = dict(os.environ, DAW_LIBRARY=str(run/"library.sqlite3"), DAW_KB=str(run/"kb"),
               DAW_RUN=str(run), TEMP=str(run/"tmp"), TMP=str(run/"tmp"), PC_STAGE=str(run/"pc"),
               DAW_OPEN_BROWSER="0", PYTHONUTF8="1")
    with (run/"head.txt").open("xb") as f:
        for args in (["rev-parse","HEAD"],["status","-sb"]):
            subprocess.run(["git",*args], cwd=root, check=True, stdout=f)
    py = [sys.executable,"-m"]
    npm = ["npm.cmd" if os.name=="nt" else "npm","--prefix","frontend","run"]
    steps = {
        "teacher":[("dialogue50",py+["tools.teacher_dialogues35","--output",str(run/"turns")]),
                   ("packet",py+["tools.review_dialogues35",str(run/"turns"),str(run/"review.html")])],
        "catalog":[("buildKB",py+["tools.coach_kb","build"])],
        "dialogues":[(m,py+["tools."+m,"--output",str(run/(m+".json"))]) for m in ("conversations35","eval_scope35")],
        "inventory":[(m,py+["tools."+m]) for m in ("coverage35","study_navigation35")],
        "python":[("pytest",py+["pytest","-q","--tb=short",*cases])],
        "web":[(m.replace(":","-"),npm+[m]) for m in ("lint","typecheck","test:unit","build")],
        "edge":[("edge",npm+["test:e2e:pc","--","--workers="+env.get("PC_WORKERS","1"),"--output="+str(run/"results"),*cases])],
        "diff":[("diff",["git","diff","--check"])],
        "probe":[("probe",py+list(cases))],
    }
    for split in ("dev", "held"):
        for suffix, flags in (("", []), ("FL", ["--daw","FL Studio"])):
            name = split+suffix
            path = str(run/(name+".json"))
            steps[name] = [
                (name, py+["tools.knowledge35","--split",split,"--output",path,*flags]),
                ("audit-"+name, py+["tools.check_retrieval35",path,"--output",str(run/("audit-"+name+".json"))])
            ]
    for group in groups.split(","):
        for name,cmd in steps[group]:
            start=perf_counter()
            with (run/(name+".log")).open("xb") as log:
                code=subprocess.run(cmd,env=env,cwd=root,stdout=log,stderr=subprocess.STDOUT).returncode
            record=dict(step=name,command=cmd,exit=code,seconds=round(perf_counter()-start,3))
            with (run/"steps.jsonl").open("a",encoding="utf8") as out:
                print(json.dumps(record),file=out)
            print(name,code,flush=True)
            if code:
                return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
