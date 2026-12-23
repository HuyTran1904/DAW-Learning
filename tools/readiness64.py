"""Re-evaluate PC and corpus evidence from disk. Reporting is never authorization."""
from __future__ import annotations
import argparse
from contextlib import closing
from datetime import date,datetime,timedelta
from hashlib import sha256
import json
from math import ceil
import os
from pathlib import Path
import sqlite3

from .base62 import metadata,REGISTRY,verified
from .cost63 import scenario
from .freeze61 import assess
from .groups59 import TASKS
from .peft57 import PROFILES,identity
from .road40 import source_digest
from .store59 import safe,stream
from .warehouse59 import ROOT

RUNS=Path(".local-grading/road40/6.4")
REQUIRED={"full64":["buildKB","pytest"],"web64":["lint","typecheck","test-unit","build","diff"],
          "pc64":["edge"],"show64":["probe"],"clean64":["probe"],"launcher64":["probe"],
          "generalDev64":["dev","audit-dev"],"flDev64":["devFL","audit-devFL"],
          "finalGeneral64":["held","audit-held"],"finalFl64":["heldFL","audit-heldFL"]}
PROBES={"show64":"tools.preview40","clean64":"tools.clean40","launcher64":"tools.launcher64","scale64":"tools.load59"}


class FailedRun(ValueError):
    """A completed step returned nonzero on the current candidate."""


def receipt(label: str,steps: list[str],revision: str,catalog: str) -> Path:
    folder=max(RUNS.glob("*-"+label),key=lambda p:p.name)
    meta=json.loads(safe(folder/"run.json").read_bytes())
    stamp=datetime.strptime(folder.name[:15],"%Y%m%d-%H%M%S")
    if (not timedelta(0)<=datetime.now()-stamp<=timedelta(days=30)
            or meta["version"]!="6.4" or meta["label"]!=label or meta["source_digest"]!=revision
            or not meta["platform"].startswith("Windows-") or meta["workers"]!="1" or meta["seed"]!="0"
            or meta["catalog"]!=catalog or meta["retrieval"]!="fts" or meta["controls"]!="0" or meta["minilm_configured"]):
        raise ValueError("stale or wrong environment")
    rows=list(stream(folder/"steps.jsonl"))
    if [r["step"] for r in rows]!=steps:
        raise ValueError("missing steps")
    for r in rows:
        k=r["step"]
        if r["log_sha256"]!=sha256(safe(folder/(k+".log")).read_bytes()).hexdigest():
            raise ValueError("changed log")
        if r["exit"]!=0:
            raise FailedRun(k)
        cmd=r["command"]
        if label in PROBES and cmd[1:]!=["-m",PROBES[label]]:
            raise ValueError("wrong probe")
        if k in ("pytest","edge","test-unit"):
            c=r["counts"]
            if c["passed"]<{"pytest":2818,"edge":159,"test-unit":54}[k] or any(c[t] for t in ("failed","errors","skipped")):
                raise ValueError("incomplete suite")
        if k=="pytest" and cmd[1:]!=["-m","pytest","-q","--tb=short","--durations=6"]:
            raise ValueError("filtered suite")
        if k=="edge" and ("--workers=1" not in cmd or not cmd[-1].startswith("--output=")):
            raise ValueError("filtered browser run")
    return folder


def decision(facts: dict) -> dict:
    distribution=facts.get("tasks",{})
    covered=all(all(type(distribution.get(t,{}).get(s)) is int and distribution[t][s]>0
                    for s in ("train","dev","test")) for t in TASKS)
    train=sum(distribution.get(t,{}).get("train",0) for t in TASKS)
    ready=facts.get("tokenized")==train and covered and facts.get("permissions") is True
    eligible=train if ready else 0
    quotas=json.loads(Path(__file__).with_name("quota60.json").read_bytes())["task"]
    distribution_ok=all(distribution.get(t,{}).get("train",0)>=n for t,n in quotas.items())
    checks={
        "SOFTWARE_PC":{"pc_regression":facts.get("pc"),"recovery":facts.get("recovery")},
        "RETRIEVAL":{"retrieval_thresholds":facts.get("retrieval")},
        "SCALE_VERIFIED":{"scale":facts.get("scale")},
        "DATA_50000_READY":{"permissions":facts.get("permissions"),"independent_groups":covered,
            "tokenizer":ready,"train_50000":eligible>=50000,"task_minimum":distribution_ok},
        "TRAINER_READY":{"tiny_cpu":facts.get("tiny"),"target_forward":facts.get("forward"),
            "target_adapter_roundtrip":facts.get("adapter")},
        "RENTAL_PACKAGE_READY":{"transfer_rights":facts.get("transfer"),"clean_manifest":facts.get("bundle"),
            "linux_restore":facts.get("linux"),"budget":facts.get("budget")},
    }
    reasons={k:[n for n,v in group.items() if v is not True] for k,group in checks.items()}
    flags={k:"BLOCKED" if v else "PASS" for k,v in reasons.items()}
    for key in facts.get("failed",[]):
        if key in checks:
            flags[key]="FAIL"
    flags["TECHNICALLY_READY"]="PASS" if all(value=="PASS" for value in flags.values()) else "BLOCKED"
    flags["MODEL_ACCEPTED"]="PASS" if facts.get("expert_post_train_review") is True else "NOT_RUN"
    flags["SPEND_AUTHORIZED"]=False
    return dict(flags=flags,restrictions=sorted({n for group in reasons.values() for n in group}),
                causes=reasons,train=eligible,missing=max(0,50000-eligible),spent_vnd=0,
                train_steps={t:ceil(distribution[t]["train"]/facts["accumulation"]) for t in TASKS} if ready else None,
                decision="DO_NOT_RENT",beta=flags["MODEL_ACCEPTED"]!="PASS" or flags["TECHNICALLY_READY"]!="PASS")


def target_evidence(key: str,card: str,audit: dict) -> dict:
    from .approved57 import validated_snapshot
    from .store59 import parse
    from .peft57 import read_checkpoint
    profile="linux"+card
    info=metadata(key)
    root=Path(".local-grading/road40/6.1")
    folder=max(root.glob("*/local/snapshot.json"),key=lambda p:p.stat().st_mtime).parent
    snapshot=validated_snapshot(folder)
    freeze=snapshot["freeze"]
    if parse((folder/"snapshot.json").read_bytes())["logical"]!=audit["logical"]:
        raise ValueError("changed permissions")
    result={}
    expected=dict(identity(profile,freeze,key),template=info["template_sha256"],task="all")
    for path in sorted(Path("runs5").glob("dry-run-*/report.json"),key=lambda p:p.stat().st_mtime,reverse=True):
        proof=parse(safe(path).read_bytes())
        row=proof["report"]
        if row.get("identity")!=expected:
            continue
        if proof["exit"] or row["fixture"] or any(
                row["counts"][s]["rows"]!=audit["split"][s] or row["counts"][s]["truncated"]
                or row["counts"][s]["labels"]<=0 for s in ("train","dev")):
            raise ValueError("invalid token proof")
        result.update(tokenized=row["counts"]["train"]["rows"],tokens=row["counts"]["train"]["tokens"])
        break
    verified_tasks=set()
    for path in sorted(Path("runs5").glob("rollback-*/report.json"),key=lambda p:p.stat().st_mtime,reverse=True):
        proof=parse(safe(path).read_bytes())
        row=proof["report"]
        ident=row.get("identity",{})
        task=ident.get("task")
        if task not in TASKS or ident.get("profile") not in ("cpu","rtx5060"):
            continue
        if ident!=dict(identity(ident["profile"],freeze,key),template=info["template_sha256"],task=task):
            continue
        if proof["exit"] or row["fixture"] or not row["rollback"] or not row["base"] or not row["adapter"]:
            raise ValueError("failed adapter proof")
        cp=safe(Path(row["source"]))
        meta=read_checkpoint(cp,ident)
        if not meta.get("resumed_from") or meta["step"]!=row["step"] or meta["step"]<=meta["resumed_from"]:
            raise ValueError("resume not proven")
        verified_tasks.add(task)
    result["adapter"]=set(TASKS)==verified_tasks
    return result


def collect(key: str="4b",card: str="4090") -> dict:
    from coach import knowledge as kb
    from .train5 import evidence
    from .package63 import verify,equivalent_scores
    facts=dict(tasks={},accumulation=PROFILES["linux"+card]["accumulation"])
    run_ids={}
    problems={}
    failures=(ValueError,TypeError,KeyError,OSError,IndexError,sqlite3.Error)
    try:
        path=safe(ROOT/"editorial.sqlite3")
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
            audit,_=assess(db,ROOT/"proofs")
        facts.update(tasks=audit["distribution"],approved=audit["approved"],states=audit["states"],logical=audit["logical"],
                     transfer=audit["transfer_grants"],permissions=audit["status"]=="READY_LOCAL" and
                     date.fromisoformat(audit["permission_expiry"])>date.today())
    except failures as e:
        problems["editorial"]=type(e).__name__
    if facts.get("permissions"):
        try:
            facts.update(target_evidence(key,card,audit))
        except failures as e:
            problems["snapshot"]=type(e).__name__
    revision=None
    if RUNS.exists() and (Path(".git").exists()):
        revision=source_digest(Path.cwd())
        catalog=kb.digest(kb.catalog())
        for label,steps in {**REQUIRED,"scale64":["probe"]}.items():
            try:
                folder=receipt(label,steps,revision,catalog)
                if label=="scale64":
                    results=list(stream(folder/"probe.log"))
                    facts["scale"]=([r["rows"] for r in results]==[1000,10000,50000,62500]
                        and all(r["incomplete_blocked"] and r["scope_blocked"] and r["repeat_writes"]==0
                                and r["groups"]["possible"] and r["groups"]["rows"]==r["rows"] for r in results)
                        and results[-1]["parts"]>1)
                run_ids[label]=folder.name
            except FailedRun as e:
                gate="SCALE_VERIFIED" if label=="scale64" else "RETRIEVAL" if steps[0] in ("held","heldFL","dev","devFL") else "SOFTWARE_PC"
                facts.setdefault("failed",[]).append(gate)
                problems[label]="failed "+str(e)
            except failures as e:
                problems[label]=type(e).__name__
                # Reporting changes must never turn a failed blind audit into
                # an apparent clean slate. Older runs can only preserve FAIL,
                # never supply a PASS for a new revision.
                if steps[0] in ("held","heldFL"):
                    try:
                        old=max(RUNS.glob("*-"+label),key=lambda p:p.name)
                        prior=json.loads(safe(old/"run.json").read_bytes())["source_digest"]
                        receipt(label,steps,prior,catalog)
                    except FailedRun as failed:
                        facts.setdefault("failed",[]).append("RETRIEVAL")
                        problems[label]=f"{old.name} failed {failed} on {prior}"
                    except failures:
                        pass
    facts["pc"]=all(k in run_ids for k in REQUIRED if k not in {"generalDev64","flDev64","finalGeneral64","finalFl64"})
    facts["retrieval"]=all(k in run_ids for k in ("generalDev64","flDev64","finalGeneral64","finalFl64"))
    facts["recovery"]="launcher64" in run_ids and "pc64" in run_ids
    try:
        path=max(Path("runs5/rehearsals").glob("cpu-*/verified.json"),key=lambda p:p.stat().st_mtime)
        details=evidence(safe(path).parent,"cpu")
        facts["tiny"]=details["resume_from"]==6 and details["steps"]==12
        run_ids["tiny"]=details["run"]
    except failures as e:
        problems["cpu"]=type(e).__name__
    try:
        info=metadata(key)
        verified(key,weights=True)
        paths=sorted(Path("runs5").glob("baseline-*/report.json"),key=lambda p:p.stat().st_mtime,reverse=True)
        for path in paths:
            item=json.loads(safe(path).read_bytes())
            row=item.get("report",{})
            ident=row.get("identity",{})
            if ident.get("model")!=info["name"]:
                continue
            facts["forward"]=(item["exit"]==0 and row["fixture"] is True and len(row["base"])>=2 and
                              ident==dict(identity("cpu","fixture-only",key),task="all",template=info["template_sha256"]))
            run_ids["baseline"]=path.parent.name
            break
    except failures as e:
        problems["base"]=type(e).__name__
    try:
        folder=max(Path("runs5").glob("portable63-*"),key=lambda p:p.stat().st_mtime)
        verify(folder/"fixture bundle")
        facts["bundle"]=True
        result=json.loads(safe(folder/"proof.json").read_bytes())
        sources=list((folder/"isolated worker/runs5/rehearsals").glob("cpu-*"))
        if len(sources)!=1 or not result["return_folder"].startswith("return63-") or Path(result["return_folder"]).name!=result["return_folder"]:
            raise ValueError("ambiguous return")
        original=safe(sources[0])
        restored=safe(Path("runs5/rehearsals")/result["return_folder"])
        from .rehearsal5 import config
        proof=json.loads(safe(original/"verified.json").read_bytes())
        if proof["status"]!="PASS" or proof["config"]!=config("cpu") or proof["adapter"]!=result["adapter"]:
            raise ValueError("stale bundle")
        for src in (original/"continuous",original/"resume",original/"reload",restored/"resume",restored/"reload"):
            step=json.loads(safe(src/"step.json").read_bytes())
            if (step["base_hash"]!=result["base_hash"] or step["config"]!=proof["config"] or step["step"]!=12
                    or step["adapter_sha256"]!=result["adapter"]
                    or sha256(safe(src/"fixture-only.safetensors").read_bytes()).hexdigest()!=result["adapter"]
                    or sha256(safe(src/"state.safetensors").read_bytes()).hexdigest()!=step["sha256"]
                    or step["rollback"]!=step["baseline"]
                    or not equivalent_scores(step["final"],proof["final"],src==restored/"reload")):
                raise ValueError("invalid portable artifact")
        facts["linux"]=(result["linux"] is True and result["rollback"] is True and result["host"]=="Linux"
                        and result["offline"] is True and bool(result["image"]))
        run_ids["bundle"]=folder.name
    except failures as e:
        problems["package"]=type(e).__name__
    pricing=Path("docs/coach-roadmap/v6/prices.json")
    if pricing.exists():
        price=json.loads(pricing.read_bytes())[card]
        estimate=scenario(card,price,facts.get("tokens"),1,100000)
        facts["budget"]=(estimate["short_vnd"]==0 and
                          date.today()-date.fromisoformat(price["date"])<=timedelta(days=7))
    return dict(**decision(facts),facts=facts,receipts=run_ids,invalid_or_missing=problems,base=key,card=card,
                source_digest=revision,as_of=date.today().isoformat())


def main() -> int:
    p=argparse.ArgumentParser()
    p.add_argument("--base",choices=list(REGISTRY),default="4b")
    p.add_argument("--card",choices=["3090","4090"],default="4090")
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    report=collect(args.base,args.card)
    folder=safe(Path(os.environ["DAW_RUN"]))
    if folder.parent!=RUNS.resolve():
        raise ValueError("use road40 6.4")
    (folder/"readiness.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    lines=["# Điều kiện trước khi thuê GPU","",f"Còn thiếu {report['missing']:,} mẫu. Chi phí đã dùng 0 đồng.",""]
    for field,value in report["flags"].items():
        lines.extend([f"## {field} · {value}","",*["- "+s for s in report["causes"].get(field,[])],""])
    lines.append("Xem docs/coach-roadmap/v6/GPU-READINESS.md để xử lý các điều kiện còn thiếu.")
    (folder/"readiness.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    print(json.dumps(report))
    return 2 if args.check and report["flags"]["TECHNICALLY_READY"]!="PASS" else 0


if __name__=="__main__":
    raise SystemExit(main())
