"""Offline readiness and data gates. Never imports an accelerator runtime."""
from __future__ import annotations

import argparse
from importlib.metadata import version, PackageNotFoundError
import json
from math import ceil, isfinite
from pathlib import Path
import shutil
import sys
from tempfile import mkdtemp

from coach import knowledge as kb
from .corpus53 import ROOT, VERSION, save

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
    return dict(status=status,evidence=verified,decision="DO_NOT_RENT",spent_vnd=0,authorized_vnd=0,
        scenario_vnd=BUDGET,buffer_percent=20,estimates={key:estimate(prices[key]) for key in ("3090","4090")},
        restrictions=["missing_rights","no_disjoint_splits",
                      "no_linux_rehearsal","no_teacher_review"],train_steps=None)


def audit(folder: Path) -> dict:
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
    blocked=any(folder.glob("revoked-*.json")) or any(x["source"] in revoked for x in rows)
    for x in rows:
        if "candidate" in x and kb.digest(x["candidate"])!=x["digest"]:
            raise ValueError("candidate changed")
    # A review bundle has no transferable grants or independently frozen splits.
    # Never derive eligibility from a user-editable counter or a verdict.
    return dict(version=VERSION,status="BLOCKED",rows=len(rows),eligible=0,exported=0,
                withdrawn=blocked,issues=["editorial_only","unverified_rights","missing_splits"])


def doctor() -> dict:
    versions={}
    for name in ("torch","transformers","peft","bitsandbytes","accelerate"):
        try:
            versions[name]=version(name)
        except PackageNotFoundError:
            versions[name]=None
    return dict(python=sys.version.split()[0],packages=versions,free_disk=shutil.disk_usage(".").free,
                ram_mib=memory_info(),cuda="NOT_RUN",training="NOT_RUN")


def memory_info() -> tuple[int,int]:
    from coach.runtime40 import memory
    return memory()


def main() -> int:
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command",choices=["doctor","prepare","audit","export","readiness"])
    cli.add_argument("--folder",type=Path)
    cli.add_argument("--cpu-proof",type=Path)
    cli.add_argument("--cuda-proof",type=Path)
    cli.add_argument("--prices",type=Path,default=Path("docs/coach-roadmap/v5/prices.json"))
    args=cli.parse_args()
    root=Path("runs5")
    root.mkdir(exist_ok=True)
    out=Path(mkdtemp(prefix=args.command+"-",dir=root))
    try:
        if args.command=="doctor":
            report=doctor()
        elif args.command=="readiness":
            report=readiness(json.loads(args.prices.read_text("utf8")),args.cpu_proof,args.cuda_proof)
        elif not args.folder:
            raise ValueError("missing folder")
        else:
            report=audit(args.folder)
        code=2 if report.get("status")=="BLOCKED" else 0
    except (OSError,TypeError,ValueError,KeyError,OverflowError) as exc:
        report=dict(status="FAIL",error=type(exc).__name__)
        code=1
    save(out/"report.json",dict(command=args.command,exit=code,report=report))
    print(out,json.dumps(report))
    return code


if __name__=="__main__":
    raise SystemExit(main())
