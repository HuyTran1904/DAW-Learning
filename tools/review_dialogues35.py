"""Make a local, blinded review page from a complete frozen dialogue run."""
import argparse
from collections import Counter
import json
from pathlib import Path
from urllib.parse import urlsplit

from api.coaching import source
from api.mix_coach import Advice
from coach import knowledge as kb
from coach.review import exclusive
from .conversations35 import cases
from .teacher_dialogues35 import valid_links


def review_turn(entry: dict, question: str, known: dict, generation: str) -> dict:
    if entry["question"] != question:
        raise ValueError("different dialogue")
    answer = Advice.model_validate(entry["answer"])
    if answer.observations or answer.clips or answer.demo_seconds or answer.listen_window:
        raise ValueError("text review only")
    if not valid_links(answer, known) or any(urlsplit(s.url).scheme!="https" for s in answer.sources):
        raise ValueError("unverified reference")
    if answer.sources and answer.index_version != generation:
        raise ValueError("different reference generation")
    return dict(question=question, summary=answer.summary, explanation=answer.explanation,
                action=answer.next_action, verify=answer.verify, practice=answer.practice,
                reflection=answer.reflection, limits=[s for s in answer.limitations if not s.startswith("Ollama ")],
                missing=answer.missing_inputs,
                links=[dict(title=s.title, section=s.section, author=s.author, url=s.url) for s in answer.sources])


def dialogues(run: Path) -> list[list[dict]]:
    summary = json.loads((run/"summary.json").read_text("utf8"))
    rows = cases()
    if summary["dialogues"] != len(rows):
        raise ValueError("incomplete run")
    version = summary["version"]
    banned = set(kb.revoked(kb.DEFAULT))
    known = {source(r).id:source(r) for r in kb.catalog() if r["id"] not in banned}
    pack = []
    for i, row in enumerate(rows, 1):
        record = json.loads((run/f"{i:02}.json").read_text("utf8"))
        if record["version"] != version or len(record["turns"]) != 2:
            raise ValueError("invalid dialogue record")
        pack.append([review_turn(turn, row[key], known, version)
                     for turn, key in zip(record["turns"], ("first","followup"), strict=True)])
    return pack


def prepare(run: Path, output: Path) -> None:
    pack = dialogues(run)
    data = json.dumps(dict(id=kb.digest(pack), rows=pack), ensure_ascii=False)
    template = Path(__file__).with_suffix(".html").read_text("utf8")
    page = template.replace("__PACK__", data.replace("<", r"\u003c"))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf8") as f:
        f.write(page)


DIMENSIONS = ("retrieval","answer","citation","music","teaching","action",
              "beginner","continuity","personal","genre")
RATINGS = ("pass","change","unsure","na","")


def summarize(pack: list[list[dict]], sheet: dict) -> dict:
    """Count one review at a time. Do not disclose comments or infer a release grade."""
    if not isinstance(sheet,dict) or sheet.get("id") != kb.digest(pack):
        raise ValueError("wrong review pack")
    answers = sheet.get("answers")
    if not isinstance(answers,list) or len(answers) != len(pack):
        raise ValueError("wrong review length")
    for row in answers:
        if (not isinstance(row,dict) or set(row) != {*DIMENSIONS,"note"}
                or not isinstance(row["note"],str) or len(row["note"]) > 3000
                or any(row[key] not in RATINGS for key in DIMENSIONS)):
            raise ValueError("invalid review")
    counts = {}
    for key in DIMENSIONS:
        tally = Counter(row[key] for row in answers)
        counts[key] = {mark or "unrated":tally[mark] for mark in RATINGS}
    return dict(id=sheet["id"], counts=counts,
                complete=sum(all(row[key] for key in DIMENSIONS) for row in answers),
                revisit=[i for i,row in enumerate(answers,1)
                         if any(row[key] in ("change","unsure") for key in DIMENSIONS)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--sheet", type=Path)
    args = parser.parse_args()
    if args.sheet:
        if args.sheet.stat().st_size > 2_000_000:
            raise ValueError("oversized review")
        sheet = json.loads(args.sheet.read_text("utf8"))
        exclusive(args.output, summarize(dialogues(args.run),sheet))
    else:
        prepare(args.run, args.output)
