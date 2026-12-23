"""Rights-bound local preparation. Never read a student database or the evaluation corpus."""
from __future__ import annotations

from collections import Counter,defaultdict
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Literal

from pydantic import Field,field_validator,model_serializer,SerializerFunctionWrapHandler
from coach import knowledge as kb
from .corpus53 import Decision,VERSION
from .prepare40 import Measurement,Permission,PRIVATE,Strict,canonical

ALIAS=r"^[A-Za-z0-9_-]{2,80}$"
HEX=r"^[a-f0-9]{64}$"
DENY=re.compile(r"\b(?:held(?:out|fl)?|sealed|private|fixture|test[-_]only)\b",re.I)


class Exchange(Strict):
    question: str
    response: str


class Example(Strict):
    """Lossless migration of the review queue, with no assumed split or approval."""
    source_set: Literal["original","consented"]
    lesson: str = Field(pattern=ALIAS)
    author: str = Field(pattern=ALIAS)
    project: str = Field(pattern=ALIAS)
    family: str = Field(pattern=ALIAS)
    provenance: str = Field(pattern=ALIAS)
    request: str
    goal: str
    readings: list[Measurement]=Field(max_length=24)
    proposed_answer: str
    reviewer_feedback: str|None=None
    revision: str
    recheck: str
    references: list[str]=Field(max_length=12)
    genre: str
    level: str
    limit: str
    origin: str
    source_revision: str
    prior: list[Exchange]=Field(default_factory=list,max_length=4)
    task: Literal["teaching","intent","review"]="teaching"
    approved: Literal[False]=False
    before: dict[str,str|int|bool]|None=None

    @model_serializer(mode="wrap")
    def legacy_shape(self,handler: SerializerFunctionWrapHandler) -> dict:
        row=handler(self)
        if self.before is None:
            row.pop("before",None)
        return row

    @field_validator("genre",mode="before")
    @classmethod
    def normalize_genre(cls,value: object) -> object:
        if isinstance(value,list) and all(isinstance(v,str) for v in value):
            value=", ".join(value) or "Chưa chỉ định"
        return value.replace(" / ",", ") if isinstance(value,str) else value


class Right(Permission):
    """Each local grant binds one source to one complete version of an example."""
    digest: str = Field(pattern=HEX)
    proof: str = Field(pattern=HEX)
    reviewer: str = Field(pattern=ALIAS)
    expires: date
    display: bool
    retrieval: bool
    transfer: bool
    release: bool


def normalized(text: str) -> str:
    return " ".join(re.findall(r"\w+",canonical(text)))


def assign(rows: list[dict]) -> dict[str,str]:
    """Keep connected components intact, including reused sources and near copies."""
    parents={x["lesson"]:x["lesson"] for x in rows}
    if len(parents)!=len(rows):
        raise ValueError("duplicate lesson")
    def find(a: str) -> str:
        while a!=parents[a]:
            parents[a]=parents[parents[a]]
            a=parents[a]
        return a
    def merge(a: str,b: str) -> None:
        a,b=find(a),find(b)
        parents[max(a,b)]=min(a,b)
    owner={}
    postings: dict[tuple[str,str],set[str]]=defaultdict(set)
    features={}
    for row in rows:
        lesson=row["lesson"]
        links=[(k,row[k]) for k in ("author","project","family")]
        links.extend(("source",key) for key in [row["provenance"],*row["references"]])
        for name,value in links:
            merge(lesson,owner.setdefault((name,canonical(value)),lesson))
        for name in ("request","proposed_answer"):
            text=normalized(row[name])
            merge(lesson,owner.setdefault((name,text),lesson))
            tokens=text.split()
            grams={" ".join(tokens[i:i+2]) for i in range(len(tokens)-1)}
            if len(grams)<4:
                continue
            common=Counter(k for g in grams for k in postings[name,g])
            for key,overlap in common.items():
                if overlap/(len(grams)+features[key,name]-overlap)>=.8:
                    merge(lesson,key)
            features[lesson,name]=len(grams)
            for g in grams:
                postings[name,g].add(lesson)
    groups=defaultdict(list)
    for key in parents:
        groups[find(key)].append(key)
    if len(groups)<3:
        return {}
    targets={"train":.8,"dev":.1,"test":.1}
    assigned=Counter()
    output={}
    clusters=sorted(groups.values(),key=lambda g:(-len(g),min(g)))
    for pos,cluster in enumerate(clusters):
        missing=[k for k in targets if not assigned[k]]
        options=missing if len(clusters)-pos==len(missing) else targets
        split=max(options,key=lambda k:targets[k]*len(rows)-assigned[k])
        assigned[split]+=len(cluster)
        output.update(dict.fromkeys(cluster,split))
    return output


def clean_example(item: Example) -> bool:
    content=item.model_dump(exclude={"revision","source_revision"})
    if item.task=="intent":
        # Scan decoded fields, not the escaping added by nested JSON serialization.
        try:
            content["proposed_answer"]=json.loads(item.proposed_answer)
        except (ValueError,RecursionError):
            return False
    text=json.dumps(content,ensure_ascii=False)
    if PRIVATE.search(text) or DENY.search(text) or not normalized(item.request):
        return False
    if any(not re.fullmatch(ALIAS,ref) for ref in item.references):
        return False
    if item.task=="intent":
        from coach.music_request import Proposal
        try:
            if item.before is None:
                Proposal.model_validate_json(item.proposed_answer)
            else:
                from .intent60 import check_intent
                check_intent(item.before,item.request,item.proposed_answer)
        except ValueError:
            return False
    return bool((item.task=="intent" or item.before is None) and (item.task!="review" or item.readings))


def project(item: Example) -> dict:
    """Positive allowlist. Feedback, grading, provenance and subsequent answers stay out."""
    content={"question":item.request,"level":item.level,"goal":item.goal,"genre":item.genre}
    if item.before is not None:
        if item.task!="intent" or not clean_example(item):
            raise ValueError("unexpected prior state")
        content["prior"]=item.before
    if item.readings:
        content["measurements"]=[m.model_dump() for m in item.readings]
    prompt=("Phân loại yêu cầu âm nhạc bằng JSON theo schema action." if item.task=="intent"
            else "Hướng dẫn FL Studio bằng tiếng Việt. Chỉ dùng dữ kiện đã có, nêu giới hạn và cách nghe lại.")
    if item.before is not None:
        prompt="Đọc yêu cầu thay đổi vòng nhạc và trả JSON Decision phiên bản 2."
    messages=[dict(role="system",content=prompt)]
    for turn in item.prior:
        messages.extend([dict(role="user",content=turn.question),dict(role="assistant",content=turn.response)])
    messages.append(dict(role="user",content=json.dumps(content,ensure_ascii=False,sort_keys=True)))
    messages.append(dict(role="assistant",content=item.proposed_answer))
    return dict(task=item.task,genre=item.genre,messages=messages)


def local_lines(folder: Path,name: str) -> list[str]:
    p=folder/name
    if not p.exists():
        return []
    if p.resolve().parent!=folder.resolve() or p.stat().st_size>16*2**20:
        raise ValueError("invalid sidecar")
    return p.read_text("utf8").splitlines()


def assess(folder: Path,rows: list[dict],revoked: set[str]) -> tuple[dict,dict[str,list[dict]]]:
    approvals={}
    withdrawn=set(revoked)
    by_id={r["key"]:r for r in rows}
    if len(rows)!=len(by_id):
        raise ValueError("duplicate key")
    for line in local_lines(folder,"decisions.jsonl"):
        d=Decision.model_validate_json(line)
        row=by_id.get(d.item)
        if (not row or d.digest!=row.get("digest") or d.day>date.today() or
                not re.fullmatch(ALIAS,d.reviewer) or PRIVATE.search(d.reason)):
            raise ValueError("unbound decision")
        if d.verdict=="revoke":
            withdrawn.add(row["source"])
        approvals[d.item,d.role]=d
    rights={}
    for line in local_lines(folder,"rights.jsonl"):
        grant=Right.model_validate_json(line)
        key=grant.provenance,grant.digest
        if key in rights:
            raise ValueError("ambiguous permission")
        proof=folder/"proofs"/grant.proof
        if (proof.resolve().parent!=folder.resolve()/"proofs" or not proof.is_file()
                or not 0<proof.stat().st_size<=2**20 or sha256(proof.read_bytes()).hexdigest()!=grant.proof):
            raise ValueError("missing permission evidence")
        rights[key]=grant
        if grant.withdrawn:
            withdrawn.add(grant.provenance)
    decisions=[]
    good=[]
    projections={}
    all_items=[]
    duplicates=set()
    live=kb.catalog()
    counts=Counter(r["id"] for r in live)
    catalog={(r["id"],kb.chapter_key(r["id"],r["section"],unique=counts[r["id"]]==1)):r for r in live}
    for row in rows:
        key=row["key"]
        record=dict(key=key,issues=[])
        decisions.append(record)
        errors=record["issues"]
        if row["state"]!="quarantine":
            errors.append(row["state"])
            continue
        try:
            item=Example.model_validate(row["candidate"])
        except ValueError:
            errors.append("invalid_schema")
            continue
        if (item.lesson!=key or row["digest"]!=kb.digest(row["candidate"]) or
                row["source"] not in [item.provenance,*item.references]):
            raise ValueError("source mismatch")
        if not clean_example(item):
            errors.append("privacy_or_task")
            continue
        if row.get("internal",True):
            ref=catalog.get((row["source"],key))
            if not ref or ref["checksum"]!=item.source_revision or not kb.permitted(ref):
                errors.append("stale_source")
        signature=normalized(item.request),normalized(item.goal)
        if signature in duplicates:
            errors.append("duplicate")
        duplicates.add(signature)
        all_items.append(item.model_dump())
        if (folder/("revoked-"+row["digest"]+".json")).exists():
            errors.append("withdrawn")
        for sid in {item.provenance,*item.references}:
            right=rights.get((sid,row["digest"]))
            if sid in withdrawn:
                errors.append("withdrawn")
            elif (not right or right.expires<=date.today() or not right.training or
                  not (right.original or right.consent) or
                  (sid==item.provenance and not (right.original if item.source_set=="original" else right.consent))):
                errors.append("unverified_rights")
        people=set()
        for role in ("teacher","owner"):
            verdict=approvals.get((key,role))
            if not verdict or verdict.verdict!="accept":
                errors.append("no_"+role)
            else:
                people.add(canonical(verdict.reviewer))
        if not errors and (len(people)!=2 or canonical(item.author) in people):
            errors.append("independent_review")
        if not errors:
            good.append(item.model_dump())
            projections[key]=project(item)
        record["issues"]=sorted(set(errors))
    splits=assign(good)
    batches={s:[] for s in ("train","dev","test")}
    if splits:
        for key,split in sorted(splits.items()):
            batches[split].append(projections[key])
    for row in decisions:
        if not row["issues"]:
            if splits:
                row["split"]=splits[row["key"]]
            else:
                row["issues"].append("missing_splits")
    issues=Counter(k for r in decisions for k in r["issues"])
    if not splits:
        issues["missing_splits"]=1
    report=dict(version=VERSION,status="READY_LOCAL" if splits else "BLOCKED",rows=len(rows),
        eligible=len(splits),approved=len(good),split_ready=bool(splits),exported=0,
        candidate_split_possible=bool(assign(all_items)),withdrawn=bool(withdrawn) or bool(issues["withdrawn"]),
        issues=dict(issues),decisions=decisions,split={s:len(v) for s,v in batches.items()},
        source_digest=kb.digest(rows),freeze=kb.digest(batches))
    return report,batches

def incoming(folder: Path) -> list[dict]:
    """Optional authored material in the isolated local review folder, no arbitrary input paths."""
    proposals=[]
    for n,line in enumerate(local_lines(folder,"incoming.jsonl"),1):
        try:
            item=Example.model_validate_json(line)
        except ValueError:
            proposals.append(dict(key=f"invalid-{n}",source="invalid",state="invalid_schema"))
            continue
        if not item.lesson.startswith("local-") or not clean_example(item):
            proposals.append(dict(key=f"invalid-{n}",source="invalid",state="privacy_or_task"))
            continue
        data=item.model_dump()
        proposals.append(dict(key=item.lesson,digest=kb.digest(data),candidate=data,internal=False,
                              source=item.provenance,state="quarantine"))
    return proposals
