"""Offline readiness check only. No training or transcript export."""
from collections import Counter
import json
from pathlib import Path
import re
from typing import Literal
from unicodedata import normalize

from pydantic import BaseModel, ConfigDict, Field

from coach import knowledge as kb


class Strict(BaseModel):
    model_config=ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True, str_min_length=1,
                            str_max_length=1200, allow_inf_nan=False)


class Measurement(Strict):
    criterion: str
    value: float
    unit: str
    method: str
    window: str


class Candidate(Strict):
    source_set: Literal["original","consented"]
    lesson: str
    author: str
    project: str
    family: str
    provenance: str
    request: str
    goal: str
    readings: list[Measurement] = Field(max_length=24)
    approved_answer: str
    reviewer_feedback: str
    revision: str
    recheck: str
    references: list[str] = Field(max_length=12)
    split: Literal["train","dev","test"]
    approved: bool


class Permission(Strict):
    provenance: str
    training: bool
    consent: bool
    withdrawn: bool
    original: bool
    reviewer: str


PRIVATE=re.compile(r"@|://|[\\/]|\b\d[\d .()-]{7,}\d\b|\b\S+\.(?:flp|mid|wav|mp3|midi)\b",re.I)


def canonical(s: str) -> str:
    return " ".join(normalize("NFKC",s).casefold().split())


def audit(rows: list[Candidate], grants: list[Permission], revoked: set[str]) -> dict:
    """Reject the whole batch on leakage, collisions, missing or revoked permission."""
    errors: Counter[str]=Counter()
    rights={p.provenance:p for p in grants}
    if len(rights)!=len(grants):
        errors["ambiguous_permission"]+=1
    owner={}
    seen=set()
    for row in rows:
        grant=rights.get(row.provenance)
        if not grant or grant.withdrawn or not grant.training or not row.approved:
            errors["not_authorized"]+=1
        elif ((row.source_set=="consented" and not grant.consent)
              or (row.source_set=="original" and not grant.original)):
            errors["consent_or_origin"]+=1
        for ref in row.references:
            ref_grant=rights.get(ref)
            if ref in revoked or not ref_grant or ref_grant.withdrawn or not ref_grant.training:
                errors["source_permission"]+=1
        if row.provenance in revoked:
            errors["revoked"]+=1
        raw=row.model_dump_json()
        if PRIVATE.search(raw) or re.search(r"\bheld(?:out)?\b",raw,re.I):
            errors["private_or_sealed"]+=1
        pair=(canonical(row.request),canonical(row.goal))
        if pair in seen:
            errors["duplicate"]+=1
        seen.add(pair)
        for field in ("lesson","author","project","family","provenance","request","approved_answer"):
            key=(field,canonical(getattr(row,field)))
            if owner.setdefault(key,row.split)!=row.split:
                errors["split_leakage"]+=1
    return dict(rows=len(rows),eligible=0 if errors else len(rows),issues=dict(errors),
                missing=sorted({"train","dev","test"}-{r.split for r in rows}),
                status="BLOCKED" if errors or not rows else "MANUAL_PRIVACY_REVIEW_REQUIRED",exported=0)


def main(folder: Path) -> None:
    folder.mkdir(parents=True,exist_ok=False)
    for model in (Candidate,Permission):
        with (folder/(model.__name__+".schema.json")).open("x",encoding="utf8") as f:
            json.dump(model.model_json_schema(),f,indent=2)
    report=audit([],[],kb.revoked(kb.DEFAULT))
    (folder/"readiness.json").write_text(json.dumps(report),encoding="utf8")
    print(report)


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--audit",type=Path,help="Private input folder, candidates.json and grants.json")
    args=p.parse_args()
    if args.audit:
        try:
            candidates=[Candidate.model_validate(r) for r in json.loads((args.audit/"candidates.json").read_text("utf8"))]
            permissions=[Permission.model_validate(r) for r in json.loads((args.audit/"grants.json").read_text("utf8"))]
            print(audit(candidates,permissions,kb.revoked(kb.DEFAULT)))
        except (ValueError,TypeError):
            raise SystemExit("Invalid data. No output written.") from None
    else:
        main(args.folder)
