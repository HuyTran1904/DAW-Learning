"""Offline readiness and data gates. Never imports an accelerator runtime."""
from __future__ import annotations

import argparse
from importlib.metadata import version, PackageNotFoundError
import json
import os
import subprocess
from math import ceil, isfinite
from pathlib import Path
import shutil
import sys
from tempfile import mkdtemp

from coach import knowledge as kb
from .corpus53 import ROOT, VERSION, save
from .batch57 import assess, incoming, Example, Right

BUDGET=100_000
MINUTES=("setup","download","train","evaluation","save")
FEES=("storage_vnd","transfer_vnd","payment_vnd")
FIELDS=("usd_hour","vnd_usd",*MINUTES,*FEES)
STATUS={"PIPELINE_VERIFIED":"NOT_RUN","LOCAL_QLORA_VERIFIED":"NOT_RUN","DATA_READY":"BLOCKED",
        "RENTAL_PACKAGE_READY":"BLOCKED","MODEL_ACCEPTED":"NOT_RUN"}


def estimate(data: dict) -> dict:
    if any(data.get(k) is None for k in FIELDS) or not data.get("source") or not data.get("date"):
        return {"total_vnd":None,"max_training_hours":None}
    for k in FIELDS:
        x=data[k]
        if type(x) not in (float,int) or not isfinite(x) or x<0:
            raise ValueError("invalid cost")
    rate=data["usd_hour"]*data["vnd_usd"]
    if rate<=0:
        raise ValueError("invalid rate")
    overhead=sum(data[k] for k in FEES)
    setup=sum(data[k] for k in MINUTES if k!="train")/60
    total=ceil((rate*(setup+data["train"]/60)+overhead)*1.2)
    available=max(0,(BUDGET/1.2-overhead)/rate-setup)
    return dict(total_vnd=total,max_training_hours=int(available*100)/100)


def evidence(folder: Path,device: str) -> dict:
    from .rehearsal5 import ROOT as scope,config,digest,STEPS,MID
    if folder.resolve().parent!=scope:
        raise ValueError("only local fixture evidence")
    proof=json.loads((folder/"verified.json").read_bytes())
    if proof["config"]!=config(device) or proof["status"]!="PASS":
        raise ValueError("stale control")
    rows={}
    for stage in ("continuous","stop","resume","reload"):
        path=folder/stage
        row=json.loads((path/"step.json").read_bytes())
        if (row["config"]!=proof["config"] or row["step"]!=(MID if stage=="stop" else STEPS)
                or row["rollback"]!=row["baseline"] or row["baseline"]!=proof["baseline"]
                or row["sha256"]!=digest((path/"state.safetensors").read_bytes())
                or row["adapter_sha256"]!=digest((path/"fixture-only.safetensors").read_bytes())
                or stage!="stop" and (row["adapter_sha256"]!=proof["adapter"] or row["final"]!=proof["final"])):
            raise ValueError("inconsistent proof")
        rows[stage]=row
    full=rows["continuous"]
    if (len(full["loss"])!=STEPS or full["loss"]!=rows["stop"]["loss"]+rows["resume"]["loss"]
            or not all(isfinite(x) for x in full["loss"])):
        raise ValueError("incomplete rehearsal")
    return dict(run=folder.name,fixture=True,steps=STEPS,resume_from=MID,base=proof["config"]["base"],
                device=full["device"],torch=full["torch"],loss=[full["loss"][0],full["loss"][-1]],
                adapter=proof["adapter"],peak_allocated_bytes=full["peak_bytes"])


def readiness(prices: dict,cpu: Path|None=None,cuda: Path|None=None) -> dict:
    status=STATUS.copy()
    verified={}
    if cpu:
        verified["cpu"]=evidence(cpu,"cpu")
        status["PIPELINE_VERIFIED"]="PASS"
    if cuda:
        verified["cuda"]=evidence(cuda,"cuda")
        status["LOCAL_QLORA_VERIFIED"]="PASS"
    from .readiness64 import collect
    current=collect()
    status.update(current["flags"])
    status["DATA_READY"]=status["DATA_50000_READY"]
    return dict(status=status,evidence=verified,readiness=current,decision="DO_NOT_RENT",spent_vnd=0,authorized_vnd=0,
        scenario_vnd=BUDGET,buffer_percent=20,estimates={key:estimate(prices[key]) for key in ("3090","4090")},
        restrictions=current["restrictions"],train_steps=current["train_steps"])


def prepare(folder: Path) -> tuple[dict,dict[str,list[dict]]]:
    if not folder.resolve().is_relative_to(ROOT) or folder.name!="review":
        raise ValueError("only isolated editorial batches")
    def read(name: str) -> object:
        path=folder/(name+".json")
        if not path.resolve().is_relative_to(folder.resolve()):
            raise ValueError("wrong path")
        return json.loads(path.read_text("utf8"))
    manifest,rows,metadata=read("manifest"),read("queue"),read("records")
    if not isinstance(manifest,dict) or not isinstance(rows,list) or not isinstance(metadata,list):
        raise ValueError("invalid format")
    if (manifest["version"]!=VERSION or manifest["queue_digest"]!=kb.digest(rows)
            or manifest["records_digest"]!=kb.digest(metadata)
            or len(rows)!=len(metadata) or len(rows)!=manifest["records"]):
        raise ValueError("wrong version or checksum")
    ids=[x["key"] for x in rows]
    if len(set(ids))!=len(ids) or ids!=[x["key"] for x in metadata]:
        raise ValueError("duplicate or mismatched identity")
    index=folder.parent/"kb"
    if not index.resolve().is_relative_to(ROOT):
        raise ValueError("wrong index")
    kb.verify(index,manifest["index"])
    revoked=set(kb.revoked(index))
    rows=rows+incoming(folder)
    for x in rows:
        if "candidate" in x and kb.digest(x["candidate"])!=x["digest"]:
            raise ValueError("candidate changed")
    report,batches=assess(folder,rows,revoked)
    report["index"]=manifest["index"]
    return report,batches


def audit(folder: Path) -> dict:
    return prepare(folder)[0]


def export(folder: Path,out: Path) -> dict:
    report,batches=prepare(folder)
    if report["status"]!="READY_LOCAL":
        return report
    if not out.resolve().is_relative_to(Path("runs5").resolve()):
        raise ValueError("local runs only")
    # A test transcript never enters an exported directory. Freeze only its digest.
    staged=out/"pending"
    staged.mkdir()
    try:
        for split in ("train","dev"):
            with (staged/(split+".jsonl")).open("x",encoding="utf8") as f:
                for row in batches[split]:
                    f.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+"\n")
        confirmed=audit(folder)
        if confirmed!=report:
            raise ValueError("review changed")
        report["exported"]=len(batches["train"])+len(batches["dev"])
        save(staged/"manifest.json",dict(version=VERSION,scope="local-only",transfer=False,
             review_run=folder.resolve().parent.relative_to(ROOT).as_posix(),
             release=False,source_digest=report["source_digest"],freeze=report["freeze"],
             checksums={k:kb.digest(v) for k,v in batches.items()},split=report["split"]))
        staged.rename(out/"local")
    except BaseException:
        for filename in ("train.jsonl","dev.jsonl","manifest.json"):
            (staged/filename).unlink(missing_ok=True)
        staged.rmdir()
        raise
    return report


def doctor(out: Path,profile: str,base: str="0.5b") -> dict:
    from .peft57 import PROFILES
    if base=="8b" and profile=="rtx5060":
        raise PermissionError("8B on GPU disabled")
    if PROFILES[profile].get("plan_only"):
        raise ValueError("cannot verify planned machine locally")
    versions={}
    for name in ("torch","transformers","peft","bitsandbytes","accelerate"):
        try:
            versions[name]=version(name)
        except PackageNotFoundError:
            versions[name]=None
    device=PROFILES[profile]["device"]
    py=Path(".ml5/venv/Scripts/python.exe" if os.name=="nt" else ".ml5/venv/bin/python")
    result=dict(python=sys.version.split()[0],app_packages=versions,free_disk=shutil.disk_usage(".").free,
                ram_mib=memory_info(),cuda="NOT_RUN",training="NOT_RUN",write_access=True,ml="NOT_INSTALLED")
    if py.exists():
        env=dict(os.environ,HF_HUB_OFFLINE="1",CUDA_VISIBLE_DEVICES="0" if device=="cuda" else "-1",
                 OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
        with (out/"worker.log").open("xb") as log:
            check=subprocess.run([str(py),"-m","tools.doctor57",str(out),device,base],env=env,
                                 stdout=log,stderr=subprocess.STDOUT,timeout=90)
        if check.returncode:
            result.update(ml="FAIL",status="FAIL")
            return result
        result["ml"]=json.loads((out/"doctor.json").read_bytes())
        if device=="cuda":
            result.update(cuda="PASS")
    return result


def memory_info() -> tuple[int,int]:
    from coach.runtime40 import memory
    return memory()


ML_COMMANDS=("dry-run","baseline","fit","resume","evaluate","compare","verify","rollback","smoke")


def launch(args: argparse.Namespace,out: Path) -> tuple[dict,int]:
    from .peft57 import PROFILES
    from .approved57 import validated
    if args.command not in ("dry-run","baseline","smoke") and not args.folder:
        return dict(status="BLOCKED",reason="requires approved local export"),2
    if args.command=="smoke" and (args.base!="0.5b" or args.folder or args.source or args.profile not in ("cpu","rtx5060")):
        raise ValueError("smoke only supports isolated fixtures")
    if args.folder:
        if args.command=="baseline":
            raise ValueError("baseline control only")
        if args.folder.name!="local":
            return dict(status="BLOCKED",reason="requires approved local export"),2
        validated(args.folder)
    if args.command in ("resume","evaluate","compare","verify","rollback") and not args.source:
        raise ValueError("checkpoint required")
    if args.command in ("fit","resume") and args.task=="all":
        raise ValueError("one task at a time")
    py=Path(".ml5/venv/Scripts/python.exe" if os.name=="nt" else ".ml5/venv/bin/python")
    device=PROFILES[args.profile]["device"]
    if args.command=="smoke":
        command=[str(py),"-m","tools.rehearsal5","--device",device]
    else:
        command=[str(py),"-m","tools.peft57",args.command,"--profile",args.profile,
                "--out",str(out),"--limit",str(args.limit),"--task",args.task,"--base",args.base,
                "--interval",str(args.interval),"--minutes",str(args.minutes)]
        if args.folder:
            command.extend(["--folder",str(args.folder)])
        if args.source:
            command.extend(["--source",str(args.source)])
    env=dict(os.environ,HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",
             OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",TOKENIZERS_PARALLELISM="false",
             CUDA_VISIBLE_DEVICES="0" if device=="cuda" and args.command!="dry-run" else "-1")
    print(out,flush=True)
    with (out/"worker.log").open("xb") as log:
        result=subprocess.run(command,env=env,stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:
        failure=out/"failure.json"
        details=json.loads(failure.read_bytes()) if failure.is_file() else {}
        return dict(status="FAIL",worker_exit=result.returncode,**details),1
    return (dict(status="PASS",fixture=True) if args.command=="smoke" else
            json.loads((out/"result.json").read_bytes())),0


def main() -> int:
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command",choices=["doctor","package","prepare","audit","export","readiness",*ML_COMMANDS])
    cli.add_argument("--folder",type=Path,help="Review bundle for audit or approved local export for PEFT")
    cli.add_argument("--profile",choices=("cpu","rtx5060","linux3090","linux4090"),default="cpu")
    cli.add_argument("--source",type=Path,help="Checkpoint from an approved local run")
    cli.add_argument("--task",choices=("teaching","intent","review","all"),default="all")
    cli.add_argument("--limit",type=int,default=1,help="Maximum additional steps in a bounded pilot")
    cli.add_argument("--base",choices=("0.5b","4b","8b"),default="0.5b")
    cli.add_argument("--interval",type=int,default=10)
    cli.add_argument("--minutes",type=int,default=30)
    cli.add_argument("--cpu-proof",type=Path)
    cli.add_argument("--cuda-proof",type=Path)
    cli.add_argument("--prices",type=Path,default=Path("docs/coach-roadmap/v5/prices.json"))
    args=cli.parse_args()
    root=Path("runs5")
    root.mkdir(exist_ok=True)
    out=Path(mkdtemp(prefix=args.command+"-",dir=root))
    try:
        if args.command=="package" or (args.command=="verify" and args.source and args.source.name=="rehearsal bundle"):
            from . import package57
            if args.folder or (args.command=="package" and args.source):
                raise ValueError("bundles exclude local data")
            report=package57.build(out/"rehearsal bundle") if args.command=="package" else package57.verify(args.source)
            save(out/"report.json",dict(command=args.command,exit=0,report=report))
            print(out,json.dumps(report))
            return 0
        if args.command in ML_COMMANDS:
            report,code=launch(args,out)
            save(out/"report.json",dict(command=args.command,exit=code,report=report))
            print(json.dumps(report))
            return code
        if args.command=="doctor":
            report=doctor(out,args.profile,args.base)
        elif args.command=="readiness":
            report=readiness(json.loads(args.prices.read_text("utf8")),args.cpu_proof,args.cuda_proof)
        elif not args.folder:
            raise ValueError("missing folder")
        else:
            report=export(args.folder,out) if args.command=="export" else audit(args.folder)
            if args.command=="prepare":
                save(out/"example.schema.json",Example.model_json_schema())
                save(out/"right.schema.json",Right.model_json_schema())
            save(out/"decisions.json",report.pop("decisions"))
        # readiness reports independent gates. A successful report can still prohibit rental.
        code=0 if args.command=="readiness" else {"BLOCKED":2,"FAIL":1}.get(report.get("status"),0)
    except (OSError,TypeError,ValueError,KeyError,OverflowError,subprocess.SubprocessError) as exc:
        report=dict(status="FAIL",error=type(exc).__name__)
        code=1
    save(out/"report.json",dict(command=args.command,exit=code,report=report))
    print(out,json.dumps(report))
    return code


if __name__=="__main__":
    raise SystemExit(main())
