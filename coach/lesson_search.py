"""Offline phrase matching shared by Studio and the mentor."""
import csv
from pathlib import Path
import re
import unicodedata

from .curriculum import BY_ID
from .goal_questions import first_action


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(re.findall(r"[^\W_]+", plain))


def load_terms(path: Path = Path(__file__).with_name("lesson_terms.tsv")) -> dict[str, tuple[str, ...]]:
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            key = row["skill"]
            if key in result or key not in BY_ID or not row.get("terms") or None in row:
                raise ValueError(f"Từ khóa bài học thiếu hoặc trùng. {key}")
            terms = [normalize(x) for x in row["terms"].split("|")]
            if not all(terms):
                raise ValueError(f"Từ khóa rỗng. {key}")
            result[key] = tuple(dict.fromkeys([normalize(BY_ID[key].title), *terms]))
    if result.keys() != BY_ID.keys():
        raise ValueError("Thiếu từ khóa tìm kiếm trong giáo trình.")
    return result


TERMS = load_terms()


def lesson_matches(query: str) -> list[str]:
    """Prefer whole titles and longer expressions without matching substrings inside words."""
    action = first_action(query)
    if action:
        return [action.lesson] if action.lesson else []
    phrase = normalize(query)
    if not phrase:
        return []
    words = f" {phrase} "
    ranked = []
    for key, terms in TERMS.items():
        hits = [term for term in terms if f" {term} " in words]
        if hits:
            longest = max(hits, key=lambda text: (len(text.split()), len(text)))
            ranked.append(((phrase == terms[0], phrase == longest, len(longest.split()), len(longest)), key))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [key for _, key in ranked[:3]]
