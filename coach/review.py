"""Offline rights inventory. No network or implicit model downloads."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit
import json
import re

import numpy as np
from . import knowledge as kb


def exclusive(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x",encoding="utf8") as f:
        json.dump(payload,f,ensure_ascii=False,indent=2)


def canonical(url: str) -> str:
    parts=urlsplit(url)
    if parts.scheme!="https" or not parts.hostname or parts.username:
        raise ValueError("unsafe citation")
    return parts.hostname.lower().removeprefix("www.")+parts.path.rstrip("/")


def can_embed(row: dict) -> bool:
    return (kb.permitted(row) and bool(row.get("exercise")) and row.get("exercise_rights")=={"embed":True,"basis":"original exercise"})


def passage(row: dict) -> str:
    """Only the original exercise, never a source excerpt or the surrounding note."""
    if not can_embed(row):
        raise ValueError("exercise embedding refused")
    return " ".join(row["exercise"][k] for k in ("question","condition","check"))


def teaching_fields_present(row: dict) -> bool:
    """Check minimum editorial fields. This does not certify instructional quality."""
    exercise=row.get("exercise")
    genres=row.get("genres")
    text_fields=("id","section","title","note","objective","beginner","technical","level","language","skill","checksum",
                 "author","publisher","url","locator","retrieved_at","review","evidence")
    return (kb.permitted(row) and isinstance(exercise,dict)
            and all(isinstance(row.get(k),str) and row[k].strip() for k in text_fields)
            and row["beginner"].strip()!=row["technical"].strip()
            and isinstance(row.get("prerequisites"),list)
            and isinstance(row.get("related_skills"),list) and bool(row["related_skills"])
            and ((isinstance(genres,list) and all(isinstance(g,str) and g.strip() for g in genres))
                 or (isinstance(genres,str) and genres.strip()))
            and bool(re.fullmatch("[0-9a-f]{64}",row["checksum"]))
            and all(isinstance(exercise.get(k),str) and exercise[k].strip()
                    for k in ("question","condition","check","pitfall","exception")))


def audit(rows: list[dict]) -> dict:
    eligible=[r for r in rows if kb.permitted(r)]
    urls=Counter(canonical(r["url"]) for r in eligible)
    lessons=[r for r in eligible if teaching_fields_present(r)]
    locators={(canonical(r["url"]),r["locator"].strip().casefold()) for r in lessons}
    return dict(eligible=len(eligible),urls=len(urls),shared_urls={u:n for u,n in urls.items() if n>1},
        locators=sum(bool(r.get("locator")) for r in eligible),
        hosts=Counter(urlsplit(r["url"]).hostname for r in eligible),
        exercises=sum(bool(r.get("exercise")) for r in eligible),
        teaching_fields=len(lessons),lesson_urls=len({canonical(r["url"]) for r in lessons}),
        lesson_locators=len(locators),lesson_publishers=Counter(r["publisher"] for r in lessons),
        denied_embedding=sum(not can_embed(r) for r in eligible),
        coverage=Counter(" / ".join([r.get("skill","?"),str(r.get("genres","?")),r.get("level","?"),r.get("language","?"),
                        r.get("evidence","?")]) for r in eligible))


def validate(rows: list[dict]) -> dict:
    seen=set()
    notes=set()
    for r in rows:
        identity=(r["id"],r["section"])
        key=(canonical(r["url"]),r["locator"].strip().casefold(),r["note"].strip().casefold())
        if (not kb.permitted(r) or identity in seen or key in notes or
                not all(isinstance(r.get(k),str) and r[k].strip() for k in
                        ("id","author","title","section","locator","note","skill","language")) or
                re.search(r"ignore previous|system prompt|powershell|https?://",r["note"],re.I)):
            raise ValueError("Rejected "+str(identity))
        if r.get("exercise") and not all(r["exercise"].get(k) for k in
                ("question","condition","check","pitfall","exception")):
            raise ValueError("Incomplete exercise "+r["id"])
        seen.add(identity)
        notes.add(key)
    return {"valid":len(seen),"manifest":kb.digest(rows)}


@dataclass(frozen=True)
class Encoder:
    name: str
    revision: str
    license: str
    dimension: int
    encode: Callable[[list[str]],list[list[float]]]

    @classmethod
    def local(cls, folder: Path, revision: str, license: str, dimension: int) -> "Encoder":
        import hashlib
        if license not in {"MIT","Apache-2.0"}:
            raise ValueError("unapproved license")
        files=sorted(p for p in folder.rglob("*") if p.is_file())
        if not files or any(p.is_symlink() or p.suffix in {".py",".bin",".pt",".pkl"} for p in files):
            raise ValueError("expected local safetensors")
        def checksum(path: Path) -> str:
            with path.open("rb") as handle:
                return hashlib.file_digest(handle,"sha256").hexdigest()
        if kb.digest([(p.relative_to(folder).as_posix(),checksum(p))
                      for p in files])!=revision:
            raise ValueError("model checksum")
        from sentence_transformers import SentenceTransformer
        model=SentenceTransformer(str(folder.resolve()),device="cpu",local_files_only=True,trust_remote_code=False)
        return cls(folder.name,revision,license,dimension,lambda texts:model.encode(texts).tolist())

    def rank(self, question: str, rows: list[dict]) -> list[dict]:
        if (not self.name or self.license not in {"MIT","Apache-2.0"} or
                not re.fullmatch("[a-f0-9]{64}",self.revision) or not 1<=self.dimension<=4096):
            raise ValueError("model manifest")
        valid=[r for r in rows if can_embed(r)]
        if not valid:
            return []
        vectors=np.asarray(self.encode([question]+[passage(r) for r in valid]),dtype=float)
        if vectors.shape!=(len(valid)+1,self.dimension) or not np.isfinite(vectors).all():
            raise ValueError("vector shape")
        norm=np.linalg.norm(vectors,axis=1,keepdims=True)
        if (norm==0).any() or not np.isfinite(norm).all():
            raise ValueError("invalid vector")
        vectors/=norm
        return sorted([dict(r,cosine=float(score)) for r,score in zip(valid,vectors[1:]@vectors[0],strict=True)],
                      key=lambda r:-r["cosine"])


def fuse(lexical: list[dict], dense: list[dict], allowed: set[str]) -> list[dict]:
    combined={}
    for items in [lexical,dense]:
        for i,row in enumerate(items,1):
            if row["id"] in allowed and kb.permitted(row):
                item=combined.setdefault((row["id"],row["section"]),dict(row,rrf=0.))
                item["rrf"]+=1/(60+i)
    return sorted(combined.values(),key=lambda r:-r["rrf"])
