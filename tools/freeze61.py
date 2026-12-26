"""Require independent, version-bound decisions and evidence before any release."""
from __future__ import annotations

from collections import Counter,defaultdict
from contextlib import closing
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
from uuid import uuid4

from coach import knowledge as kb
from .batch57 import Example,Right,project
from .groups59 import plan,equivalent,template
from .prepare40 import canonical,PRIVATE
from .review61 import validate
from .store59 import check_ready,current,data,digest,logical,publish,safe
from .warehouse59 import examples


def assess(db: sqlite3.Connection,proofs: Path) -> tuple[dict,dict[str,str]]:
    if db.execute("SELECT kind FROM scope").fetchone()!=("editorial",):
        raise PermissionError("technical fixtures")
    before=logical(db)
    grants={}
    revoked={v for v, in db.execute("SELECT id FROM revoked")}
    from .approved57 import revoked_sources
    removed=revoked_sources()
    revoked.update(removed)
    earliest=None
    for _,_,payload in current(db,"rights"):
        r=Right.model_validate_json(data(payload))
        if r.withdrawn:
            revoked.add(r.provenance)
            continue
        key=(r.digest,r.provenance)
        if key in grants:
            raise ValueError("ambiguous permission")
        proof=safe(proofs/r.proof)
        if (not r.training or not (r.original or r.consent) or r.expires<=date.today()
                or not proof.is_file() or not 0<proof.stat().st_size<=2**20
                or sha256(proof.read_bytes()).hexdigest()!=r.proof):
            continue
        grants[key]=r
        earliest=min(earliest or r.expires,r.expires)
    decisions=defaultdict(list)
    serious=Counter()
    for _,_,payload in current(db,"decisions"):
        if payload.get("version")=="5.3.1":
            # Old rationale is retained, but it has no serious-error assessment.
            if payload.get("verdict")=="revoke":
                revoked.add(payload["item"])
            continue
        record=validate(db,payload)
        if record.verdict=="revoke":
            revoked.add(record.item)
        if record.serious:
            serious[record.item]+=1
        decisions[record.item,record.role].append(record)
    issues=Counter()
    states=Counter()
    rejected_families=Counter()
    for r in examples(db):
        if serious[r["lesson"]]:
            rejected_families[r["family"]]+=serious[r["lesson"]]
    catalog=kb.catalog()
    source_counts=Counter(r["id"] for r in catalog)
    live={kb.chapter_key(r["id"],r["section"],unique=source_counts[r["id"]]==1):r for r in catalog if kb.permitted(r)}
    approved=set()
    disjoint=[]
    unique=set()
    transferable=set()
    raw=Counter()
    for r in examples(db,raw):
        key=r["lesson"]
        reasons=[]
        sources={r["provenance"],*r["references"]}
        if revoked.intersection({key,*sources}):
            reasons.append("withdrawn")
        if key in live:
            if live[key]["checksum"]!=r["source_revision"]:
                reasons.append("stale")
        elif not key.startswith("local-"):
            reasons.append("unverified_source")
        if serious[key] or rejected_families[r["family"]]>=2:
            reasons.append("serious")
        if any(not r[k].strip() or PRIVATE.search(r[k]) for k in ("limit","request","goal","proposed_answer","recheck")):
            reasons.append("quality")
        if r["task"]=="review" and any(not all([m["criterion"],m["method"],m["window"],m["unit"]]) for m in r["readings"]):
            reasons.append("measurement")
        can_transfer=True
        owners={canonical(v.reviewer) for v in decisions[key,"owner"] if v.verdict=="accept"}
        for source in sources:
            g=grants.get((r["candidate_digest"],source))
            if not g or (source==r["provenance"] and not (g.original if r["source_set"]=="original" else g.consent)):
                reasons.append("rights")
            elif canonical(g.reviewer) not in owners:
                reasons.append("unconfirmed_grant")
            if not g or not g.transfer:
                can_transfer=False
        reviewers={canonical(r["author"])}
        for role in ("teacher","owner"):
            votes=decisions[key,role]
            if not votes or any(v.verdict!="accept" for v in votes):
                reasons.append(role)
            else:
                people={canonical(v.reviewer) for v in votes}
                if reviewers.intersection(people):
                    reasons.append("conflict")
                reviewers.update(people)
        # One target per approved surface variant. A different author or a
        # transposed prompt alone does not make a second training example.
        signature=(r["task"],equivalent(r["request"]) or template(r["request"]))
        if not reasons and signature in unique:
            reasons.append("variant")
        if reasons:
            states[reasons[0]]+=1
            issues.update(set(reasons))
        else:
            unique.add(signature)
            approved.add(key)
            if can_transfer:
                transferable.add(key)
        disjoint.append({k:r[k] for k in ("lesson","author","provenance","references","family","project","request","proposed_answer","task")})
    feasibility,all_splits=plan(disjoint)
    splits={k:v for k,v in all_splits.items() if k in approved}
    by_task=defaultdict(Counter)
    for r in disjoint:
        if r["lesson"] in splits:
            by_task[r["task"]][splits[r["lesson"]]]+=1
    if not by_task or any(set(group)!={"train","dev","test"} for group in by_task.values()):
        splits={}
        by_task.clear()
    if not splits:
        states["insufficient_groups"]+=len(approved)
    else:
        states["eligible"]+=len(splits)
    states.update({k:v for k,v in raw.items() if k!="pending"})
    if before!=logical(db) or removed!=revoked_sources():
        raise ValueError("changed during audit")
    exportable=bool(splits) and all(k in transferable for k,s in splits.items() if s in ("train","dev"))
    return dict(scope="local",transfer=False,transfer_grants=exportable,release=False,status="READY_LOCAL" if splits else "BLOCKED",
                generation=check_ready(db),revocations=digest(removed),logical=before,groups=feasibility,issues=issues,states=states,
                approved=len(approved),distribution=dict(by_task),permission_expiry=earliest.isoformat() if earliest else None,
                split={s:sum(v==s for v in splits.values()) for s in ("train","dev","test")},tokenized=None),splits


def freeze(db: sqlite3.Connection,proofs: Path,out: Path) -> dict:
    report,splits=assess(db,proofs)
    if not splits:
        return report
    if safe(out).exists():
        raise FileExistsError
    # A snapshot is never an authorization to spend or send. No sealed rows.
    work=out.with_name("pending-"+uuid4().hex)
    work.mkdir()
    manifests={}
    for name in ("train","dev"):
        def rows():
            for r in examples(db):
                if splits.get(r["lesson"])==name:
                    yield dict(id=r["lesson"],digest=r["candidate_digest"],
                               payload=project(Example.model_validate({k:v for k,v in r.items() if k in Example.model_fields})))
        manifests[name]=publish(work/name,name,rows())["digest"]
    if assess(db,proofs)!=(report,splits):
        raise ValueError("revoked during build")
    from .snapshot78 import validate_rows
    baseline=report
    report=dict(report,schema="7.8",parts=manifests,assignment_digest=digest(splits),seed=5001)
    validate_rows(work,report,splits,date.today())
    (work/"snapshot.json").write_bytes(data(report))
    with db:
        db.execute("BEGIN IMMEDIATE")
        if check_ready(db)!=report["generation"] or assess(db,proofs)!=(baseline,splits):
            raise ValueError("changed before publish")
        work.rename(out)
    return report
