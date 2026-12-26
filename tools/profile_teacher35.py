"""Local, warm retrieval and offline Coach latency on open development prompts."""
from collections.abc import Callable
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from api.coaching import Question, coach
from coach import knowledge


def benchmark(questions: list[str], run: Callable[[str], object]) -> dict[str, float]:
    run(questions[0])
    durations = []
    for question in questions:
        started = perf_counter()
        run(question)
        durations.append((perf_counter() - started) * 1000)
    return {
        "p50_ms": round(median(durations), 2),
        "p95_ms": round(sorted(durations)[int(.95 * len(durations))], 2),
    }


def profile() -> dict:
    prompts = []
    for bank in sorted((Path(__file__).resolve().parents[1] / "tests").glob("teaching_*35.tsv")):
        with bank.open(encoding="utf8") as stream:
            prompts.extend(row["goal"] for row in csv.DictReader(stream, delimiter="\t"))
    questions = prompts[::8]
    if not questions:
        raise ValueError("Missing development prompts")
    with TemporaryDirectory() as folder:
        root = Path(folder)
        return {
            "index": knowledge.build(root),
            "count": len(questions),
            "sample": sha256(json.dumps(questions).encode()).hexdigest(),
            "search": benchmark(questions, lambda q: knowledge.search(q, root)),
            "coach": benchmark(questions, lambda q: coach(Question(question=q, local=False), root=root)),
        }


if __name__ == "__main__":
    print(json.dumps(profile(), indent=2))
