"""Count practice objectives once against the PC roadmap. Never auto-label new notes."""
import json
from pathlib import Path
from typing import Iterable

from coach import knowledge as kb

TARGETS = {
    "studio": ("FL Studio và MIDI",80),
    "theory": ("Nhạc lý và hòa âm",70),
    "rhythm": ("Nhịp, groove và pocket",60),
    "song": ("Giai điệu và sáng tác",45),
    "form": ("Bố cục",40),
    "design": ("Thiết kế âm thanh",35),
    "mix": ("Mixing",55),
    "master": ("Mastering",25),
    "vocal": ("Sản xuất giọng hát",35),
    "ear": ("Luyện tai",20),
    "style": ("Sản xuất theo thể loại",35),
}


def coverage(rows: Iterable[dict]) -> dict:
    assignments=json.loads(Path(__file__).with_suffix(".json").read_text("utf8"))
    groups: dict[str,list[str]]={key:[] for key in (*TARGETS,"other","unassigned")}
    seen:set[str]=set()
    for row in rows:
        exercise=row.get("exercise") or {}
        if not kb.permitted(row) or not all(exercise.get(k) for k in ("question","condition","check","pitfall","exception")):
            continue
        if not all(row.get(k) for k in ("objective","beginner","technical","author","publisher","url","locator","checksum","review","retrieved_at")):
            continue
        key=row["id"]+":"+row["section"]
        if key in seen:
            raise ValueError("Duplicate lesson "+key)
        seen.add(key)
        groups[assignments.get(key,"unassigned")].append(key)
    report=[dict(name=name,target=target,count=len(groups[k]),remaining=max(0,target-len(groups[k])),
                 items=sorted(groups[k])) for k,(name,target) in TARGETS.items()]
    return dict(eligible=len(seen),counted=sum(r["count"] for r in report),
                remaining=sum(r["remaining"] for r in report),groups=report,
                other=sorted(groups["other"]),unassigned=sorted(groups["unassigned"]))


if __name__=="__main__":
    revoked=set(kb.revoked(kb.DEFAULT))
    snapshot=coverage(row for row in kb.catalog() if row["id"] not in revoked)
    print(json.dumps(snapshot,ensure_ascii=True,indent=2))
