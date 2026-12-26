"""6.9 coverage policy. Never grants training or transfer permission."""
from collections import Counter,defaultdict
from contextlib import closing
from datetime import date
from hashlib import sha256
from pathlib import Path
import json
import os
import sqlite3
from .freeze61 import assess
from .warehouse59 import ROOT,inventory,examples,validate
from .store59 import current,data,safe,logical
from .review61 import validate as ballot
from .prepare40 import canonical

QUOTA=json.loads(Path(__file__).with_name("quota60.json").read_bytes())


def targets()->dict:
    if len(QUOTA["topics"])!=17 or sum(QUOTA["topics"].values())!=50000 or QUOTA["task"]!={"intent":10000,"teaching":30000,"review":10000}:
        raise ValueError("unexpected policy")
    return {t:dict(train=n,dev=n//8,test=n//8) for t,n in QUOTA["task"].items()}


def decide(f:dict)->dict:
    def count(n:object)->int:
        return n if type(n) is int and n>0 else 0
    observed=f.get("distribution",{})
    gaps={t:{s:max(0,n-count(observed.get(t,{}).get(s))) for s,n in target.items()} for t,target in targets().items()}
    splits={s:sum(count(observed.get(t,{}).get(s)) for t in targets()) for s in ("train","dev","test")}
    topics=f.get("topics",{})
    missing={t:max(0,n-count(topics.get(t))) for t,n in QUOTA["topics"].items()}
    checks={k:f.get(k) is True for k in ("groups","permissions","labels","independent","split_safe","tokenizer","export")}
    checks.update(quantity=splits["train"]>=50000,distribution=not any(sum(row.values()) for row in gaps.values()),
                  topics=not any(missing.values()) and sum(count(topics.get(t)) for t in missing)==splits["train"],
                  unique=count(f.get("distinct"))==sum(splits.values())==count(f.get("approved"))>0,
                  tokens=count(f.get("tokenized"))==splits["train"]>0)
    return dict(version="6.9",checks=checks,ready=all(checks.values()),transfer=f.get("transfer") is True,
                splits=splits,deficit=gaps,topic_deficit=missing)


def verified(db:sqlite3.Connection,splits:dict)->tuple[Counter,int]:
    # Extra proof records supplement rather than replace historical ballots.
    votes=defaultdict(set)
    for _,_,row in current(db,"decisions"):
        if row.get("version")=="6.1":
            v=ballot(db,row)
            if v.verdict=="accept":
                votes[v.item,v.role].add(canonical(v.reviewer))
    valid=set()
    fields={}
    for _,_,p in current(db,"proofs"):
        if p.get("version")!="6.9":
            continue
        sha=p["proof"]
        if len(sha)!=64 or not set(sha)<=set("0123456789abcdef"):
            raise ValueError("invalid proof")
        path=safe(ROOT/"proofs"/sha)
        if not path.is_file() or not 0<path.stat().st_size<=2**20 or sha256(path.read_bytes()).hexdigest()!=sha:
            continue
        if date.fromisoformat(p["expires"])<=date.today():
            continue
        if p["role"] in {"teacher","owner"}:
            valid.add((canonical(p["reviewer"]),p["role"]))
        elif p["role"]=="label":
            key=p["digest"]
            if key in fields:
                raise ValueError("duplicate primary topic")
            fields[key]=p
    topics=Counter()
    approved=0
    for row in examples(db):
        uid=row["lesson"]
        if uid not in splits:
            continue
        label=fields.get(row["candidate_digest"],{})
        if label.get("topic") not in QUOTA["topics"] or not all(label.get(k) for k in ("language","file","evidence_status")):
            continue
        if canonical(label["reviewer"]) not in votes[uid,"teacher"]:
            continue
        if any(not votes[uid,role] or any((alias,role) not in valid for alias in votes[uid,role]) for role in ("teacher","owner")):
            continue
        approved+=1
        if splits[uid]=="train":
            topics[label["topic"]]+=1
    return topics,approved


def status()->dict:
    with closing(sqlite3.connect(safe(ROOT/"editorial.sqlite3").as_uri()+"?mode=ro",uri=True)) as db:
        validate(db)
        inv=inventory(db)
        audit,splits=assess(db,ROOT/"proofs")
        topics,verified_rows=verified(db,splits)
        counts=dict(db.execute("SELECT kind,count(*) FROM active GROUP BY kind"))
        dimensions=Counter()
        for r in examples(db):
            dimensions[(r["task"],r["level"],r["genre"],r["source_set"])]+=1
        permissions=audit["status"]=="READY_LOCAL" and date.fromisoformat(audit["permission_expiry"])>date.today()
        facts=dict(distribution=audit["distribution"],topics=topics,approved=audit["approved"],distinct=len(splits),
                   groups=audit["groups"]["possible"],permissions=permissions,labels=verified_rows==len(splits)>0,
                   independent=verified_rows==len(splits)>0,split_safe=bool(splits) and audit["groups"]["possible"],
                   export=False,transfer=audit["transfer_grants"],tokenizer=False,tokenized=0)
        if permissions and splits:
            from .readiness64 import target_evidence
            try:
                proof=target_evidence("4b","4090",audit)
                if proof.get("tokens",0)>0 and proof["tokenized"]==audit["split"]["train"]:
                    facts.update(tokenizer=True,tokenized=proof["tokenized"],export=True)
            except (OSError,ValueError,KeyError,TypeError,StopIteration):
                pass
        if logical(db)!=audit["logical"] or inv["fingerprint"]!=audit["logical"]:
            raise ValueError("snapshot changed")
        return dict(**decide(facts),physical=counts,generation=audit["generation"],logical=audit["logical"],
                    states=inv["states"],authors=inv["authors"],groups=inv["feasibility"],issues=audit["issues"],
                    approved=audit["approved"],verified=verified_rows,tokenized=facts["tokenized"],
                    dimensions=[dict(task=k[0],level=k[1],genre=k[2],origin=k[3],count=n) for k,n in sorted(dimensions.items())])


if __name__=="__main__":
    report=status()
    (Path(os.environ["DAW_RUN"])/"data-status.json").write_bytes(data(report))
    print(json.dumps({k:v for k,v in report.items() if k!="dimensions"},ensure_ascii=False))
    raise SystemExit(0 if report["ready"] else 2)
