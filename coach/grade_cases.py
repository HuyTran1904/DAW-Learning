"""Versioned local case storage and reproducible dataset export."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from typing import Iterable

from .grading import Exercise, RUBRICS
from .grading_library import citation, ensure_index, index, retrieve, CATALOG
from .history import database

SCHEMA = 1


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def partition(work: str) -> str:
    bucket = int(digest(work.strip().casefold().encode())[:8], 16) % 10
    return "test" if bucket == 0 else "validation" if bucket == 1 else "train"


def make_case(work: str, project: str, take: str, task: Exercise, result: dict,
              assets: dict[str, str], revision: dict | None, reflection: str,
              provenance: str = "user-submission") -> dict:
    groups = set()
    for genre in task.genres:
        label = genre.casefold()
        if "pop" in label:
            groups.add("Pop")
        if "r&b" in label or "soul" in label:
            groups.add("R&B")
        if "trap" in label:
            groups.add("Trap")
    return dict(schema=SCHEMA, analyzer="coach.audio+grading/1", original_work=work.strip(),
                project=project.strip(), take=take.strip(), split=partition(work), genres=task.genres,
                genre_groups=sorted(groups),
                market=task.market, language=task.language, skill=task.skill, stage=task.stage, goal=task.goal,
                bpm=task.bpm, grid_origin_s=task.origin, aligned=task.aligned, sections_s=list(task.sections),
                inputs=assets, input_types=sorted([*assets, *(["section-markers"] if task.sections else []),
                    *(["beat-grid"] if task.bpm and task.origin is not None and task.aligned else [])]),
                grade=result, revision=revision, reflection=reflection, provenance=provenance,
                rights="local-only", rights_basis=None, review="draft", reviewers=[], agreement=None)


def validate(cases: Iterable[dict]) -> None:
    assets: dict[str, str] = {}
    projects: dict[str, str] = {}
    seen = set()
    with CATALOG.open(encoding="utf-8-sig") as stream:
        catalog = {(s["id"],s["url"],s["section"]) for s in csv.DictReader(stream,delimiter="\t")}
    for c in cases:
        required = {"analyzer","genres","market","language","stage","goal","bpm","grid_origin_s","aligned",
                    "sections_s","inputs","grade","revision","reflection","rights","review","reviewers","agreement",
                    "schema","project","take","original_work","split","skill","provenance"}
        if not required <= c.keys() or c["schema"] != SCHEMA:
            raise ValueError("Schema ca chấm không hợp lệ.")
        if not all(isinstance(c[k],str) and c[k].strip() for k in ("project","take","original_work","goal","stage")):
            raise ValueError("Thiếu ID bài gốc, dự án, take, giai đoạn hoặc mục tiêu.")
        group = c["original_work"].casefold()
        project = c["project"].casefold()
        key = (project,c["take"].casefold())
        if key in seen or projects.setdefault(project,group) != group or partition(group) != c["split"]:
            raise ValueError("Trùng ca hoặc rò rỉ nhóm bài gốc.")
        seen.add(key)
        if c["skill"] not in RUBRICS or not c["genres"] or c["provenance"] not in {"synthetic","self-produced","user-submission","expert-reviewed"}:
            raise ValueError("Kiểm tra rubric, thể loại và nguồn gốc.")
        if c["review"] not in {"draft","approved","disputed"} or (c["review"] == "approved" and not c["reviewers"]):
            raise ValueError("Thiếu thông tin người duyệt.")
        if c["rights"] not in {"local-only","training-authorized"}:
            raise ValueError("Quyền ca chấm chưa hợp lệ.")
        if c["rights"] == "training-authorized" and not (c.get("rights_basis") or "").strip():
            raise ValueError("Cần dẫn chiếu giấy phép hoặc chấp thuận huấn luyện.")
        grade = c["grade"]
        if not {"rubric","window_s","measurements","keep","priority","limitation","action","check","sources"} <= grade.keys() or not grade["sources"]:
            raise ValueError("Ca thiếu bằng chứng hoặc nguồn.")
        for source in grade["sources"]:
            if (source.get("id"),source.get("url"),source.get("section")) not in catalog:
                raise ValueError("Trích dẫn chưa khớp mục tài liệu đã kiểm tra.")
        interval = grade["window_s"]
        duration = grade["measurements"].get("Duration (s)",0)
        if interval is not None and not (len(interval) == 2 and 0 <= interval[0] < interval[1] <= duration):
            raise ValueError("Mốc nghe nằm ngoài WAV.")
        if "mix" not in c["inputs"]:
            raise ValueError("Thiếu tham chiếu mix.")
        fingerprints = list(c["inputs"].values())
        if c["revision"]:
            revision = c["revision"]
            fingerprints.append(revision["sha256"])
            if revision.get("choice") is not None:
                if revision["choice"] not in {"Giữ A","Chọn B","Chưa nghe rõ khác biệt"} or not c["reflection"].strip():
                    raise ValueError("Lựa chọn A/B cần có lý do.")
            loop = revision.get("loop_s")
            if loop is not None:
                common = min(duration,revision["measurements"]["Duration (s)"])
                if (not revision.get("aligned") or len(loop) != 2 or
                        not 0 <= loop[0] < loop[1] <= common or loop[1]-loop[0] > 8.000001):
                    raise ValueError("Vòng lặp A/B cần nằm trong cả hai bản đã căn và dài tối đa 8 giây.")
        for h in fingerprints:
            if not re.fullmatch("[0-9a-f]{64}",h) or assets.setdefault(h,group) != group:
                raise ValueError("Audio trùng giữa hai bài gốc hoặc SHA-256 sai.")


def stored(conn: sqlite3.Connection) -> list[dict]:
    conn.execute("CREATE TABLE IF NOT EXISTS grade_cases(project TEXT, take TEXT, payload TEXT NOT NULL, PRIMARY KEY(project,take))")
    return [json.loads(row[0]) for row in conn.execute("SELECT payload FROM grade_cases ORDER BY project,take")]


def save_case(conn: sqlite3.Connection, case: dict) -> None:
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        existing = stored(conn)
        if case in existing:
            return
        validate([*existing,case])
        conn.execute("INSERT INTO grade_cases VALUES(?,?,?)", (case["project"],case["take"],line(case)))


def line(case: dict) -> str:
    return json.dumps(case, ensure_ascii=False, allow_nan=False, sort_keys=True)


def training_rows(cases: list[dict], split: str = "train") -> Iterable[dict]:
    validate(cases)
    for case in cases:
        if case["split"] == split and case["rights"] == "training-authorized" and case["review"] == "approved":
            # Include reference identifiers only in material for model training.
            sources = [{k: s[k] for k in ("id","url","section")} for s in case["grade"]["sources"]]
            yield {**case,"grade":{**case["grade"],"sources":sources}}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["index","search","validate","export","coverage"])
    p.add_argument("--db", type=Path, default=Path("practice.sqlite3"))
    p.add_argument("--input", type=Path, help="Reviewed case JSONL for validation or export")
    p.add_argument("--out", type=Path)
    p.add_argument("--split", choices=["train","validation","test"], default="train")
    p.add_argument("--query")
    p.add_argument("--skill", help="arrangement, pocket, lowend, vocal, voicing")
    args = p.parse_args()
    with database(args.db) as conn:
        if args.command == "index":
            index(conn)
            print(conn.execute("SELECT count(DISTINCT id) FROM grade_sources").fetchone()[0], "sources")
            return
        if args.command == "search":
            if not args.query:
                p.error("search requires --query")
            ensure_index(conn)
            for source in retrieve(conn,args.query,args.skill,5):
                print(source["id"],source["section"],source["note"],citation(source),sep=" | ")
            return
        cases = ([json.loads(s) for s in args.input.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
                 if args.input else stored(conn))
        validate(cases)
        if args.command == "export":
            if not args.out:
                p.error("export requires --out")
            with args.out.open("x",encoding="utf-8") as stream:
                for c in training_rows(cases,args.split):
                    stream.write(line(c)+"\n")
        elif args.command == "coverage":
            counts = Counter((g,c["skill"],"+".join(c.get("input_types",sorted(c["inputs"]))),c["review"]) for c in cases for g in c["genres"])
            for key, n in sorted(counts.items()):
                print(*key,n,sep=" | ")
        else:
            print(len(cases),"valid cases")


if __name__ == "__main__":
    main()

