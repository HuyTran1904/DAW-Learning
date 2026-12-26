"""Validate one frozen Windows build. Never authorize spending or infer learning."""
from datetime import datetime,timedelta
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
from .store59 import safe,stream,parse,data
from .road40 import source_digest

ROOT=Path(".local-grading/road40/7.0")
STEPS={
    "full70":("catalog,python",["buildKB","pytest"]),
    "web70":("web,diff",["lint","typecheck","test-unit","build","diff"]),
    "pc70":("edge",["edge"]),
    "open70":("catalog,dev,devFL",["buildKB","dev","audit-dev","devFL","audit-devFL"]),
    "finalGeneral70":("held",["held","audit-held"]),
    "finalFl70":("heldFL",["heldFL","audit-heldFL"]),
}
PROBES={"show70":"tools.preview40","launcher70":"tools.launcher64","clean70":"tools.clean40",
        "rank70":"tools.open67","dialog70":"tools.bench65","scale70":"tools.load59"}
STEPS.update({k:("probe",["probe"]) for k in PROBES})


def threshold(n:int,hit1:int,hit3:int,mrr:float)->bool:
    return n>0 and .85*n<=hit1<=hit3<=n and .92*n<=hit3 and .9<=mrr<=1


def identity()->dict:
    from api.coaching import MODEL
    from coach import knowledge as kb
    return dict(revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                source_digest=source_digest(Path.cwd()),configured_model=MODEL,catalog=kb.digest(kb.catalog()))


def require(ok:bool)->None:
    if not ok:
        raise ValueError("unverified evidence")


def receipt(folder:Path,label:str,expected:dict,*,version:str="7.0",
            specs:dict|None=None,probes:dict|None=None)->None:
    safe(folder)
    spec,steps=(specs or STEPS)[label]
    stamp=datetime.strptime(folder.name[:15],"%Y%m%d-%H%M%S")
    require(timedelta(0)<=datetime.now()-stamp<=timedelta(days=30))
    meta=parse(safe(folder/"run.json").read_bytes())
    require(safe(folder/"head.txt").read_text("utf8").splitlines()[0]==expected["revision"])
    require(meta["platform"].startswith("Windows-") and all(meta.get(k)==v for k,v in
            dict(**expected,label=label,groups=spec,version=version,workers="1",seed="0",controls="0",
                 retrieval="fts",minilm_configured=False).items()))
    rows=list(stream(folder/"steps.jsonl"))
    require([r["step"] for r in rows]==steps)
    for row in rows:
        k=row["step"]
        log=safe(folder/(k+".log")).read_bytes()
        require(sha256(log).hexdigest()==row["log_sha256"])
        cmd=row["command"]
        if k=="pytest":
            require(cmd[1:]==["-m","pytest","-q","--tb=short"])
        if k=="edge":
            require(cmd[1:]==["--prefix","frontend","run","test:e2e:pc","--","--workers=1","--output="+str(folder.resolve()/"results")])
        if k in ("test-unit","pytest","edge"):
            output=log.decode("utf8","replace")
            c=row["counts"]
            require(c["passed"]>={"pytest":2861,"edge":166,"test-unit":54}[k])
            for key in ("passed","failed","errors","skipped"):
                nums=re.findall(r"\b(\d+) "+key+r"\b",output)
                require(c[key]==(int(nums[-1]) if nums else 0) and (key=="passed" or not c[key]))
        if k=="probe":
            require(cmd[1:]==["-m",(probes or PROBES)[label]])
        if k=="buildKB":
            require(cmd[1:]==["-m","tools.coach_kb","build"])
        if k in ("lint","typecheck","build","test-unit"):
            require(cmd[1:]==["--prefix","frontend","run",k.replace("-",":")])
        if k=="diff":
            require(cmd==["git","diff","--check"])
        if k.startswith("audit-"):
            report=bound(folder,row,k+".json")
            name=k[6:]
            require(report["n"]==150 and report["split"]==name.removesuffix("FL")
                    and report["daw"]==("FL Studio" if name.endswith("FL") else ""))
            stats=report["counts"]
            require(report["retrieval"]=="PASS" and all(report["checks"].values()) and
                    threshold(150,stats["hit1"],stats["hit3"],report["mrr5"]) and not stats["unknown_refs"])
        if label in ("dialog70","dialog80"):
            r=bound(folder,row,"offline.json")
            metrics=r["report"]
            require(metrics["digest"]=="3881db72e5c0e3559ccfb897225a20680e907fac9e85b3d8971ae616c9b2380e"
                    and metrics["correct"]>=114 and metrics["dialogues"]==120 and metrics["asked"]==metrics["ask_n"]==30
                    and len(r["turns"])==372 and not any(metrics[t] for t in ("missed","denied_errors","false_play","calls")))
        if label in ("rank70","rank80"):
            results=bound(folder,row,"open67.json")
            require([r["daw"] for r in results]==["","FL Studio"])
            for r in results:
                require(r["passed"] and not r["invalid"] and not r["errors"] and r["refusals"]==15 and
                        r["n"]==135 and threshold(135,r["hit1"],r["hit3"],r["mrr5"]))
        if label in ("launcher70","launcher80"):
            require(b"Restart and occupied port checked" in log)
        if label in ("scale70","scale80"):
            measures=[parse(s) for s in log.splitlines() if s.startswith(b"{")]
            require([m["rows"] for m in measures]==[1000,10000,50000,62500] and
                    all(m["restored"] and m["tamper_blocked"] and m["disk_full_blocked"] and
                        m["first_rows"]+m["resumed_rows"]==m["rows"] and m["repeat_writes"]==0 for m in measures))
        require(row["exit"]==0)


def bound(folder:Path,row:dict,name:str):
    raw=safe(folder/name).read_bytes()
    require(sha256(raw).hexdigest()==row["outputs"][name])
    return json.loads(raw)


def collect(expected:dict)->dict:
    status={}
    for label in STEPS:
        runs=sorted(ROOT.glob("*-"+label))
        status[label]="NOT_RUN"
        for folder in reversed(runs):
            try:
                if parse((folder/"run.json").read_bytes()).get("source_digest")!=expected["source_digest"]:
                    continue
                receipt(folder,label,expected)
                status[label]="PASS"
            except (ValueError,TypeError,OSError,KeyError,IndexError):
                status[label]="FAIL"
            break
    return status


def seal_path(info:dict)->Path:
    return ROOT/("candidate-"+info["source_digest"]+".json")


def seal()->None:
    from coach.knowledge import active,build
    expected=identity()
    status=collect(expected)
    require(all(status[k]=="PASS" for k in STEPS if not k.startswith("final")))
    require(not subprocess.check_output(["git","diff","HEAD","--name-only","--","api","coach","tools","frontend","tests"]))
    root=safe(Path(os.environ["DAW_RUN"])/"kb")
    index=build(root)
    require(index==active(root))
    with safe(seal_path(expected)).open("xb") as f:
        f.write(data(dict(identity=expected,index=index,runs=status)))


def reserve(meta:dict)->None:
    from coach.knowledge import build
    require(meta["label"] in ("finalGeneral70","finalFl70") and STEPS[meta["label"]][0]==meta["groups"])
    expected=identity()
    path=safe(seal_path(expected))
    frozen=parse(path.read_bytes())
    require(frozen["identity"]==expected and frozen["index"]==build(safe(ROOT/("verify-"+meta["groups"]))))
    require(all(meta[k]==v for k,v in expected.items()))
    with path.with_suffix("."+meta["groups"]+".lock").open("xb") as f:
        f.write(data(expected))


def decision()->dict:
    from .policy69 import status
    expected=identity()
    checks=collect(expected)
    def gate(*labels:str)->str:
        outcomes={checks[k] for k in labels}
        return "FAIL" if "FAIL" in outcomes else "PASS" if outcomes=={"PASS"} else "BLOCKED"
    flags=dict(SOFTWARE_PC=gate("full70","web70","pc70","show70","clean70","launcher70"),
               DIALOGUE=gate("dialog70","full70","pc70"),STYLE_AUDIO=gate("full70","pc70"),
               RETRIEVAL=gate("open70","rank70","finalGeneral70","finalFl70"),
               TEACHING_FLOW=gate("full70","pc70"),EXPERT_REVIEW="BLOCKED",LEARNING_EVIDENCE="BLOCKED",
               DATA_50000_READY="BLOCKED",TRAINER_READY="BLOCKED",RENTAL_PACKAGE_READY="BLOCKED",MODEL_ACCEPTED="NOT_RUN")
    try:
        corpus=status()
        if corpus["ready"] and checks["scale70"]=="PASS":
            flags["DATA_50000_READY"]="PASS"
    except (ValueError,TypeError,OSError,KeyError,sqlite3.Error) as err:
        corpus={"error":type(err).__name__}
    return dict(identity=expected,checks=checks,flags=flags,corpus=corpus.get("logical"),
                SPEND_AUTHORIZED=False,decision="DO_NOT_RENT")


if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--seal"]:
        seal()
    else:
        report=decision()
        print(json.dumps(report))
        (Path(os.environ["DAW_RUN"])/"readiness70.json").write_bytes(data(report))
        raise SystemExit(2 if any(v!="PASS" for v in report["flags"].values()) else 0)
