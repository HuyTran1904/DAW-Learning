"""Offline comparison of the frozen knowledge splits. Emit aggregates only."""
import argparse
import os
from pathlib import Path
from statistics import median
from time import perf_counter, process_time
from unittest.mock import patch

from coach import hybrid, knowledge as kb
from coach.review import can_embed, exclusive
from .compare_studio import peak_memory_mib
from .knowledge35 import cases


def scores(ranks: list[int]) -> dict[str, int | float]:
    return {
        "hit1": ranks.count(1),
        "hit3": sum(0 < rank <= 3 for rank in ranks),
        "mrr5": round(sum(1 / rank for rank in ranks if rank) / len(ranks), 4),
    }


def candidate_diagnosis(lexical: list[int], served: list[int], empty: int) -> dict[str, int]:
    """Count retrieval gaps separately from ranking gaps without logging any cases."""
    if not 0 <= empty <= lexical.count(0):
        raise ValueError("invalid empty candidate count")
    improved = worsened = 0
    for before, after in zip(lexical, served, strict=True):
        if bool(before) != bool(after):
            raise ValueError("guarded ranking changed candidate coverage")
        improved += after < before
        worsened += after > before
    return dict(first=lexical.count(1), lower_in_five=sum(r > 1 for r in lexical),
                absent_with_hits=lexical.count(0) - empty, empty=empty,
                improved=improved, worsened=worsened)


def measure(items: list[dict], version: str, root: Path, folder: Path) -> dict:
    """Observe the variants from the same invocation as the actual guarded result."""
    if not items:
        raise ValueError("empty split")
    ranks: dict[str, list[int]] = {key: [] for key in (*hybrid.MODES, "serving")}
    latencies: list[float] = []
    original = hybrid.compare
    truncated = 0
    omitted = 0
    empty = 0
    observed: dict[str, list[dict]] = {}

    def capture(*args, **kwargs) -> tuple[str, dict[str, list[dict]]]:
        generation, variants = original(*args, **kwargs)
        observed.update(variants)
        return generation, variants

    start = perf_counter()
    model = hybrid.minilm(folder)  # Verify the local manifest before scoring any queries.
    load_ms = 1000 * (perf_counter() - start)
    cpu = 0.0
    fast_paths = 0
    with patch.dict(os.environ, DAW_MINILM=str(folder), DAW_RETRIEVAL="rerank"), \
            patch.object(hybrid, "compare", capture):
        for item in items:
            observed.clear()
            start = perf_counter()
            cpu_start = process_time()
            generation, served = hybrid.search(item["question"], root)
            latencies.append(1000 * (perf_counter() - start))
            cpu += process_time() - cpu_start
            if generation != version:
                raise ValueError("generation changed")
            if not observed:
                raise RuntimeError("lexical fallback during model comparison")
            if len(observed["fts"]) <= 1:
                # Do not count the absence of reranking as an evaluated
                # dense miss. Time only what the real application served.
                fast_paths += 1
                full_version, full = original(item["question"], root, model)
                if full_version != version or served != hybrid.guarded_ranking(full):
                    raise ValueError("lazy and full rankings diverged")
                observed.update(full)
            supported = {(row["id"], row["section"]) for row in observed["fts"]}
            empty += not supported
            if any((row["id"], row["section"]) not in supported for row in served):
                raise ValueError("unsupported chapter")
            missing = supported - {(row["id"], row["section"]) for row in served}
            truncated += int(bool(missing))
            omitted += len(missing)
            observed["serving"] = served
            for mode in ranks:
                rank = next((n for n, row in enumerate(observed[mode][:5], 1)
                             if row["id"] == item["expected"]), 0)
                ranks[mode].append(rank)
    return dict(questions=len(items), scores={k: scores(v) for k, v in ranks.items()},
                candidates=candidate_diagnosis(ranks["fts"], ranks["serving"], empty),
                fast_paths=fast_paths, cpu_seconds=round(cpu, 3), load_ms=round(load_ms, 2),
                first_ms=round(latencies[0], 2), median_ms=round(median(latencies), 2),
                p95_ms=round(sorted(latencies)[(95 * len(items) - 1) // 100], 2),
                truncated_queries=truncated, omitted_chapters=omitted, peak_mib=peak_memory_mib())


def main() -> None:
    cli = argparse.ArgumentParser()
    cli.add_argument("--model", type=Path, required=True)
    cli.add_argument("--split", choices=["dev", "held"], required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    items = [row for row in cases() if row["split"] == args.split]
    version = kb.build()
    summary = measure(items, version, kb.DEFAULT, args.model)
    if kb.active(kb.DEFAULT) != version:
        raise ValueError("generation changed")
    eligible = {row["id"] for row in kb.catalog() if can_embed(row)}
    summary.update(split=args.split, index=version, model=hybrid.MODEL,
                   revision=hybrid.minilm(args.model).revision,
                   eligible_sources=len(eligible),
                   eligible_questions=sum(row["expected"] in eligible for row in items))
    exclusive(args.output, summary)
    print(summary)


if __name__ == "__main__":
    main()
