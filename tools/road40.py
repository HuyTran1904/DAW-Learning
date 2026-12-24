"""Isolated PC acceptance runs. Use python -m tools.road40 VERSION LABEL GROUPS [cases ...]."""
import json
from hashlib import sha256
import re
import os
import platform
from pathlib import Path
import subprocess
import sys
from time import perf_counter, strftime
from uuid import uuid4


def source_digest(root: Path) -> str:
    source=sha256()
    files=subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z","--",
                                   "api","coach","tools","tests","frontend/src","frontend/e2e","frontend/vite.config.ts","frontend/preview40.cjs","frontend/playwright.config.ts","frontend/package.json","frontend/package-lock.json","docs/coach-roadmap/v6/requirements-linux311.txt","docs/coach-roadmap/v5/requirements-win311.txt","start-v2.cmd"],cwd=root)
    for name in sorted(set(files.split(b"\0"))-{b""}):
        path=root/name.decode("utf8")
        if path.suffix==".json" and name.startswith(b"tests/"):
            continue
        if path.suffix in {".py",".ts",".tsx",".css",".tsv",".json",".txt",".cmd",".cjs",".mjs"} and path.is_file() and not path.is_symlink() and "held" not in name.decode().lower():
            source.update(name+b"\0"+sha256(path.read_bytes()).digest())
    return source.hexdigest()


def main(version: str, label: str, groups: str, *cases: str) -> int:
    root = Path(__file__).resolve().parents[1]
    if "staged" in groups.split(",") and not os.getenv("DAW_TEST_ROOT"):
        raise ValueError("staged requires the isolated DAW_TEST_ROOT")
    if "probe" in groups.split(",") and not cases:
        raise ValueError("missing probe module")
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
    from coach import knowledge as kb
    from api.coaching import MODEL
    # Keep receipts reproducible without copying private files or sealed prompts.
    metadata=dict(seed=env.get("PYTHONHASHSEED","unset"),source_digest=source_digest(root),controls=env.get('DAW_FL_CONTROLS_PREVIEW','0'),
                  version=version, label=label, groups=groups, python=platform.python_version(),
                  platform=platform.platform(), workers=env.get("PC_WORKERS","1"), configured_model=MODEL,
                  retrieval=env.get("DAW_RETRIEVAL","fts"), minilm_configured=bool(env.get("DAW_MINILM")),
                  catalog=kb.digest(kb.catalog()), actual_model_use="See per-turn or probe results",
                  artifacts=["results","pc"])
    if version=="8.0":
        from .readiness80 import retrieval_key
        metadata["retrieval_key"]=retrieval_key(metadata["catalog"])
    if version in ("7.0","8.0"):
        metadata["revision"]=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()
        if any(g in ("held","heldFL") for g in groups.split(",")):
            if version=="8.0":
                from .readiness80 import reserve
                if cases:
                    raise ValueError("closed runner accepts no extra arguments")
            else:
                from .readiness70 import reserve
            reserve(metadata)
    (run/"run.json").write_text(json.dumps(metadata,indent=2),encoding="utf8")
    py = [sys.executable,"-m"]
    npm = ["npm.cmd" if os.name=="nt" else "npm","--prefix","frontend","run"]
    steps = {
        "providers":[("provider"+v,py+["tools.provider40",v]) for v in "ABC"],
        "teacher":[("dialogue50",py+["tools.teacher_dialogues35","--output",str(run/"turns")]),
                   ("packet",py+["tools.review_dialogues35",str(run/"turns"),str(run/"review.html")])],
        "catalog":[("buildKB",py+["tools.coach_kb","build"])],
        "dialogues":[(m,py+["tools."+m,"--output",str(run/(m+".json"))]) for m in ("conversations35","eval_scope35")],
        "inventory":[(m,py+["tools."+m]) for m in ("coverage35","study_navigation35")],
        "python":[("pytest",py+["pytest","-q","--tb=short",*cases])],
        "staged":[("staged-"+m,["npm.cmd","--prefix",str(Path(env["DAW_TEST_ROOT"])/"frontend"),"run",m])
                  for m in ("lint","typecheck","build")] if "DAW_TEST_ROOT" in env else [],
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
            if name in {"pytest","test-unit","edge"}:
                log_text=(run/(name+".log")).read_text("utf8",errors="replace")
                record["counts"]={state:int(found[-1]) if (found:=re.findall(r"\b(\d+) "+state+r"\b",log_text)) else 0
                                  for state in ("passed","failed","skipped","errors")}
            record["log_sha256"]=sha256((run/(name+".log")).read_bytes()).hexdigest()
            if version in ("7.0","8.0"):
                record["outputs"]={p.name:sha256(p.read_bytes()).hexdigest() for p in run.glob("*.json")
                                   if p.name!="run.json" and not p.is_symlink()}
            with (run/"steps.jsonl").open("a",encoding="utf8") as out:
                print(json.dumps(record),file=out)
            print(name,code,flush=True)
            if code:
                return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
