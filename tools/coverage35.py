"""Count practice objectives once against the PC roadmap. Never auto-label new notes."""
import json
from collections import Counter
from pathlib import Path
from typing import Iterable
from urllib.parse import urlsplit

from coach import knowledge as kb
from coach.review import teaching_fields_present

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
    registry=json.loads(Path(__file__).with_name("publishers35.json").read_text("utf8"))
    curriculum: Counter[str] = Counter()
    supplementary: Counter[str] = Counter()
    unverified: list[str] = []
    groups: dict[str,list[str]]={key:[] for key in (*TARGETS,"other","unassigned")}
    seen:set[str]=set()
    for row in rows:
        if not teaching_fields_present(row):
            continue
        key=row["id"]+":"+row["section"]
        if key in seen:
            raise ValueError("Duplicate lesson "+key)
        seen.add(key)
        target = assignments.get(key, "unassigned")
        groups[target].append(key)
        if target == "unassigned":
            continue
        name = row.get("publisher", "")
        publisher = registry.get(name)
        url = urlsplit(row["url"])
        if (not publisher or url.scheme != "https" or url.netloc not in publisher["hosts"]
                or not publisher["evidence"].startswith("https://")):
            unverified.append(key)
            continue
        bucket = curriculum if target in TARGETS else supplementary
        bucket[name] += 1
    report=[dict(name=name,target=target,count=len(groups[k]),remaining=max(0,target-len(groups[k])),
                 items=sorted(groups[k])) for k,(name,target) in TARGETS.items()]
    return dict(eligible=len(seen),counted=sum(r["count"] for r in report),
                remaining=sum(r["remaining"] for r in report),groups=report,
                publishers=dict(curriculum=dict(sorted(curriculum.items())),
                                supplementary=dict(sorted(supplementary.items())),
                                unverified=sorted(unverified)),
                other=sorted(groups["other"]),unassigned=sorted(groups["unassigned"]))


if __name__=="__main__":
    revoked=set(kb.revoked(kb.DEFAULT))
    snapshot=coverage(row for row in kb.catalog() if row["id"] not in revoked)
    print(json.dumps(snapshot,ensure_ascii=True,indent=2))
