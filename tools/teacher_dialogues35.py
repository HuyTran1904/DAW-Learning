"""Opt-in CPU Ollama probe on the frozen dialogues. No audio, names, or downloads."""
import argparse
from collections import Counter
from math import ceil
from pathlib import Path
from time import perf_counter

from api.coaching import MODEL, coach, source
from api.mix_coach import Advice, Question
from coach import knowledge as kb
from coach.review import exclusive
from coach.tutor import LocalOllama
from .conversations35 import cases


def valid_links(answer: Advice, known: dict) -> bool:
    ids = [s.id for s in answer.sources]
    linked = all(known.get(s.id) == s for s in answer.sources)
    linked &= all(bool(c.evidence) and set(c.evidence) <= set(ids)
                  for c in answer.claims if c.kind != "unknown")
    return linked


def assess(answer: Advice, expected: str, known: dict, version: str) -> dict:
    """Check reference identity and linkage only. Semantic review remains separate."""
    ids = [s.id for s in answer.sources]
    linked = valid_links(answer, known)
    abstain = expected == "-"
    response = "clarification" if answer.scope == "missing" else "offline"
    if answer.model_id:
        response = "plan" if any(c.kind == "explanation" for c in answer.claims) else "reflection"
    ok = (not answer.observations and linked and bool(answer.claims)
          and (not answer.model_id or answer.model_id == MODEL))
    if abstain:
        ok &= bool(answer.missing_inputs) and not ids and response == "clarification"
    else:
        ok &= bool(ids) and ids[0].split(":")[0] == expected and answer.index_version == version
    return dict(response=response, ok=ok, linked=linked,
                answer=answer.model_dump(exclude={"clips"}))


def benchmark(folder: Path) -> None:
    rows = cases()
    client = LocalOllama(cpu_only=True)
    client._require_local(MODEL)
    folder.mkdir(parents=True, exist_ok=False)
    version = kb.build()
    known = {source(r).id: source(r) for r in kb.catalog() if r["id"] not in kb.revoked(kb.DEFAULT)}
    counts: Counter[str] = Counter()
    times: list[float] = []
    passed = 0
    linked = 0
    for i, row in enumerate(rows, 1):
        turns = []
        previous = ""
        markers: list[float] = []
        for key, target in (("first", "expected"), ("followup", "next")):
            question = Question(question=row[key], previous=previous, marker=markers, local=True)
            start = perf_counter()
            answer = coach(question, client=client)
            seconds = round(perf_counter() - start, 3)
            result = assess(answer, row[target], known, version)
            counts[result["response"]] += 1
            if answer.model_id:
                times.append(seconds)
            turns.append(dict(question=row[key], seconds=seconds, **result))
            previous, markers = answer.topic, answer.listen_window
        passed += int(all(t["ok"] for t in turns))
        linked += sum(int(t["linked"]) for t in turns if t["answer"]["sources"])
        exclusive(folder/f"{i:02}.json", dict(version=version, turns=turns))
        print(i, passed, dict(counts), flush=True)
    if kb.active() != version:
        raise RuntimeError("index changed")
    times.sort()
    result = dict(version=version, model=MODEL, dialogues=len(rows), passed=passed, counts=dict(counts),
                  linked_answers=linked, verified_model_turns=len(times),
                  p95_model_seconds=times[ceil(.95*len(times))-1] if times else None,
                  teaching_review="NOT_RUN", source_entailment="NOT_RUN")
    exclusive(folder/"summary.json", result)
    print(result)
    if passed != len(rows) or not times:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    benchmark(parser.parse_args().output)
