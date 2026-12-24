"""Candidate-specific PC gates. Never authorize spending or inspect sealed examples."""
from __future__ import annotations
from datetime import date
from hashlib import sha256
from pathlib import Path
import json
import os
import re
import subprocess
from .store59 import digest,data,safe,parse,stream
from .readiness70 import identity,require,receipt,threshold,bound

ROOT=Path(".local-grading/road40/8.0")
STEPS={
    "full80":("catalog,python",["buildKB","pytest"]),
    "web80":("web,diff",["lint","typecheck","test-unit","build","diff"]),
    "pc80":("edge",["edge"]),
    "open80":("catalog,dev,devFL",["buildKB","dev","audit-dev","devFL","audit-devFL"]),
    "finalGeneral80":("held",["held","audit-held"]),
    "finalFl80":("heldFL",["heldFL","audit-heldFL"]),
}
PROBES={"show80":"tools.preview40","launcher80":"tools.launcher64","clean80":"tools.clean40",
        "rank80":"tools.open67","dialog80":"tools.bench65","scale80":"tools.load59",
        "more80":"tools.open73","chains80":"tools.bench72","model80":"tools.contrast79"}
STEPS.update({k:("probe",["probe"]) for k in PROBES})
FAULT=(OSError,ValueError,KeyError,IndexError,TypeError,AttributeError)


def retrieval_key(catalog:str)->str:
    import ast
    # Exclude labels, documentation, reports, tests, comments and release numbers.
    scripts=["knowledge","intent","hybrid","review","exercise_match","studio_task"]
    trees=[]
    for name in scripts:
        tree=ast.parse(Path("coach",name+".py").read_text("utf8"))
        for node in ast.walk(tree):
            if isinstance(node,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and ast.get_docstring(node) is not None:
                node.body=node.body[1:]
        trees.append(ast.dump(tree))
    return digest([catalog,"fts",*trees])


def current()->dict:
    info=identity()
    return dict(info,retrieval_key=retrieval_key(info["catalog"]))


def lock(folder:Path,info:dict,group:str)->None:
    require(group in ("held","heldFL") and bool(re.fullmatch("[a-f0-9]{64}",info["retrieval"])))
    with safe(folder/(info["retrieval"]+"."+group+".lock")).open("xb") as f:
        f.write(data(info))


def accept_evidence(folder:Path,item:dict,expected:dict,n:int,day:date)->dict:
    require(item["identity"]==expected and date.fromisoformat(item["expires"])>day)
    require(item["exit"]==0 and item["steps"] and all(s["exit"]==0 for s in item["steps"]))
    require(bool(re.fullmatch("[a-zA-Z0-9_-]+[.]json",item["artifact"])))
    raw=safe(folder/item["artifact"]).read_bytes()
    require(sha256(raw).hexdigest()==item["sha256"])
    stats=parse(raw)
    require(type(stats["reviewed"])==type(stats["verified"])==int and
            stats["reviewed"]==stats["verified"]>=n and stats["failed"]==0)
    return stats


def verify_traces(folder:Path,report:dict)->None:
    from coach.runtime40 import MODELS
    from coach.guidance71 import PROMPT
    from collections import Counter
    turns=safe(folder/"turns.jsonl")
    require(sha256(turns.read_bytes()).hexdigest()==report["traces"])
    require(sha256(safe(folder/"controls.json").read_bytes()).hexdigest()==report["digest"])
    rows=list(stream(turns))
    require(len(rows)==240 and len({r["trace"]["request_id"] for r in rows})==240)
    for mode in "ABCD":
        group=[r for r in rows if r["mode"]==mode]
        require([r["i"] for r in group]==list(range(60)))
        for task in ("intent","teaching","review"):
            subset=[r for r in group if r["task"]==task]
            traces=[r["trace"] for r in subset]
            total=report["report"][mode+"-"+task]
            require(len(subset)==total["n"]==20 and Counter(t["status"] for t in traces)==total["status"])
            require(sum(r["good"] for r in subset)==total["correct"])
            for field in ("calls","completed","valid"):
                require(sum(t[field] for t in traces)==total[field])
            for r in subset:
                t=r["trace"]
                require(t["calls"] in (0,1) and t["prompt_version"]==PROMPT)
                if mode in ("A","D") or not r["eligible"]:
                    require(not t["calls"] and t["status"]!="applied")
                if t["status"]=="applied":
                    require(t["completed"] and t["valid"] and not t["cached"] and t["calls"]==1 and
                            t["output_tokens"]>0 and t["input_tokens"]>0 and t["device"].startswith("GPU 0%")
                            and t["requested"]==t["received"]==MODELS[int(mode=="C")]
                            and re.fullmatch("[a-f0-9]{64}",t["digest"]) and t["input_hash"] and t["choice"])
                    if mode=="C":
                        require(t["digest"]=="0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0")
                    require(t["applied_field"]=={"intent":"routing","teaching":"reflection","review":"priority_and_check"}[task])


def validate(folder:Path,label:str,info:dict)->None:
    receipt(folder,label,info,version="8.0",specs=STEPS,probes=PROBES)
    row=list(stream(folder/"steps.jsonl"))[-1]
    if label=="full80":
        require(row["counts"]["passed"]>=3200)
    if label=="pc80":
        require(row["counts"]["passed"]>=190)
    if label=="chains80":
        result=bound(folder,row,"off.json")
        m=result["report"]
        require(m["digest"]=="fca90b3c46df8b6030a22cc768ffc233c90a8118970c78595f54003585fb10de"
                and m["dialogues"]==120 and m["correct"]>=114 and len(result["turns"])==372
                and m["calls"]==m["false_play"]==m["denied_errors"]==0)
    if label=="more80":
        both=bound(folder,row,"open73.json")
        require([r["daw"] for r in both]==["","FL Studio"])
        for r in both:
            require(r["n"]==153 and r["refusals"]==30 and not r["invalid"] and not r["errors"]
                    and threshold(153,r["hit1"],r["hit3"],r["mrr5"]))
    if label=="model80":
        report=bound(folder,row,"comparison.json")
        verify_traces(folder,report)
        require(report["digest"]=="8ff1c2c41252fa653595d7a6154559aaec67f9fbeeeada8961ff02e36e11ed44")
        for task in ("intent","teaching","review"):
            for mode in "ABCD":
                r=report["report"][mode+"-"+task]
                require(r["n"]==20 and not r["broke"])
                if mode=="A":
                    require(r["calls"]==0)
                if mode=="C":
                    require(r["calls"]>=r["valid"]>=r["status"].get("applied",0)>=3)


def collect(info:dict)->dict:
    states={}
    for label in STEPS:
        states[label]="NOT_RUN"
        for folder in sorted(ROOT.glob("*-"+label),reverse=True):
            try:
                meta=parse(safe(folder/"run.json").read_bytes())
                if meta.get("source_digest")!=info["source_digest"] or meta.get("revision")!=info["revision"]:
                    continue
                validate(folder,label,info)
                states[label]="PASS"
            except FAULT:
                states[label]="FAIL"
            break
    return states


def clean_candidate()->dict:
    require(not subprocess.check_output(["git","status","--porcelain","--","coach","api","tools","frontend","tests"]))
    info=current()
    from coach import knowledge as kb
    generation=kb.build(safe(ROOT/"verify-index"))
    return dict(identity=info,index=generation,retrieval=info["retrieval_key"],
                policy=sha256(Path("tools/quota60.json").read_bytes()).hexdigest())


def seal()->None:
    frozen=clean_candidate()
    states=collect(frozen["identity"])
    require(all(states[k]=="PASS" for k in ("full80","web80","pc80","show80","open80","rank80","more80","chains80","dialog80")))
    with safe(ROOT/("candidate-"+frozen["retrieval"]+".json")).open("xb") as f:
        f.write(data(frozen))


def reserve(meta:dict)->None:
    require(meta["label"] in ("finalGeneral80","finalFl80") and STEPS[meta["label"]][0]==meta["groups"])
    require(meta["retrieval"]=="fts" and meta["seed"]=="0" and not meta["minilm_configured"])
    frozen=clean_candidate()
    require(all(meta.get(k)==v for k,v in frozen["identity"].items()))
    require(parse(safe(ROOT/("candidate-"+frozen["retrieval"]+".json")).read_bytes())==frozen)
    lock(ROOT,frozen,meta["groups"])


def decision()->dict:
    from .policy69 import status
    from coach.review76 import MODEL
    info=current()
    states=collect(info)
    audit=status()
    def gate(*labels:str)->str:
        if any(states[k]=="FAIL" for k in labels):
            return "FAIL"
        return "PASS" if all(states[k]=="PASS" for k in labels) else "BLOCKED"
    pc=gate("full80","web80","pc80","launcher80","clean80","show80")
    result=dict(SOFTWARE_PC=pc,DIALOGUE=gate("chains80","dialog80","full80"),
        STYLE_AUDIO=gate("full80","pc80"),GENRE_REVIEW=gate("full80","pc80"),
        TEACHING_FLOW=gate("pc80","web80"),REAL_INFERENCE=gate("model80"),
        MODEL_APPLIED=gate("model80","pc80"),
        RETRIEVAL=gate("open80","rank80","more80","finalGeneral80","finalFl80"),
        FIRST_100_READY="PASS" if all(audit["checks"][k] for k in ("permissions","groups","independent","tokenizer","export","split_safe"))
            and audit["tokenized"]>=100 and all(need["train"]<=n for need,n in zip(
            (audit["deficit"][k] for k in ("intent","teaching","review")),(9980,29940,9980),strict=True)) else "BLOCKED",
        DATA_50000_READY="PASS" if audit["ready"] else "BLOCKED")
    expected=dict(**info,model=MODEL,model_digest="0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0",
                  logical=audit["logical"],policy=digest([Path("tools/quota60.json").read_text("utf8"),audit["version"]]))
    for name,n in (("MODEL_BENEFIT",60),("EXPERT_REVIEW",609),("LEARNING_EVIDENCE",12),
                   ("TRAINER_READY",1),("RENTAL_PACKAGE_READY",1)):
        try:
            folder=safe(ROOT/"verified"/name)
            record=parse((folder/"receipt.json").read_bytes())
            stats=accept_evidence(folder,record,expected,n,date.today())
            if name in ("TRAINER_READY","RENTAL_PACKAGE_READY"):
                require(audit["ready"] and stats["tokens"]>0 and stats["checkpoint_verified"]
                        and stats["snapshot"]==audit["logical"])
                if name=="RENTAL_PACKAGE_READY":
                    require(result["TRAINER_READY"]=="PASS" and audit["transfer"] and stats["cost_verified"])
            else:
                require(stats["independent"] and len(set(stats["reviewer_proofs"]))>=2)
                for proof in stats["reviewer_proofs"]:
                    require(bool(re.fullmatch("[a-f0-9]{64}",proof)) and
                            sha256(safe(Path(".corpus6/proofs")/proof).read_bytes()).hexdigest()==proof)
                if name=="EXPERT_REVIEW":
                    require(stats["fl"]==24 and stats["workshop"]==35)
                if name=="LEARNING_EVIDENCE":
                    require(stats["consented"]>=12 and stats["repeated"]>=12)
                if name=="MODEL_BENEFIT":
                    require(stats["blind_wins"]>stats["blind_losses"] and result["MODEL_APPLIED"]=="PASS")
            result[name]="PASS"
        except FAULT:
            result[name]="BLOCKED"
    return dict(version="8.0",identity=expected,steps=states,flags=result,SPEND_AUTHORIZED=False,
                action="DO_NOT_RENT",trained_model="NOT_RUN")


if __name__=="__main__":
    result=decision()
    (Path(os.environ["DAW_RUN"])/"readiness.json").write_bytes(data(result))
    print(json.dumps(result["flags"]))
    raise SystemExit(0 if all(v=="PASS" for v in result["flags"].values()) else 2)
