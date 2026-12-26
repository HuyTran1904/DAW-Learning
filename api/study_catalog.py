"""Metadata for choosing a reviewed exercise by its stable chapter reference."""
from collections import Counter
from pathlib import Path

from coach import knowledge as kb
from coach.mix_examples import LESSONS
from coach.study_groups import TARGETS, assignments
from coach.review import teaching_fields_present
from .classroom import Model


class StudyCard(Model):
    topic: str
    group: str
    publisher: str
    objective: str
    prompt: str
    section: str
    terms: list[str] | None = None
    daw: str | None = None
    listening: bool | None = None


def study_cards(root: Path, *, include_terms: bool = False, include_daw: bool = False,
                include_listening: bool = False) -> list[StudyCard]:
    groups = assignments()
    catalog = kb.catalog()
    counts = Counter(r["id"] for r in catalog)
    ids = tuple(dict.fromkeys(r["id"] for r in catalog if teaching_fields_present(r)))
    version, rows = kb.lookup(ids, root)
    cards = []
    for row in rows:
        if not teaching_fields_present(row):
            continue
        group = groups.get(row["id"] + ":" + row["section"])
        if group not in TARGETS and group != "other":
            continue
        cards.append(StudyCard(
            topic=kb.chapter_key(row["id"], row["section"], unique=counts[row["id"]] == 1),
            group=TARGETS[group][0] if group in TARGETS else "Kỹ thuật bổ trợ",
            section=row["section"], publisher=row["publisher"],
            listening=(row["id"] in LESSONS and counts[row["id"]] == 1) if include_listening else None,
            daw=kb.workstation(row["id"]) if include_daw else None,
            terms=row.get("concepts", []) if include_terms else None,
            objective=row["objective"], prompt=row["exercise"]["question"],
        ))
    if version != kb.active(root):
        raise ValueError("study index changed")
    return cards
