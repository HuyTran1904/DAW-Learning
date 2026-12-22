"""Conservative lexical matching for questions written by the curriculum editors."""
from functools import lru_cache
import re
import unicodedata

from .intent import fold


# Keep word order, instruments, numeric values and negations. No fuzzy score can
# turn a different edit, note distance or direction into a direct citation.
_PREFIX = re.compile(
    r"^(?:(?:cho )?(?:em|minh|toi) (?:hoi |muon )?|"
    r"(?:lam (?:the nao|sao)|cach)(?: de)? |tai sao |vi sao |neu )+"
)
_END = re.compile(r"(?: thi lam (?:the nao|sao)| vay| nhe)$")
_TERMS = (
    (r"giong hat", "vocal"),
    (r"cho biet|bao hieu", "bao"),
    (r"dau hieu gi", "dau hieu nao"),
    (r"chuyen phan", "doi phan"),
    (r"day them", "day hon"),
    (r"tre hon|lui sau", "tre sau"),
    (r"nghe khac (?:ra sao|the nao)", "nghe khac"),
    (r"nghe (?:ra sao|the nao)", "nghe"),
    (r"thi nghe", "nghe"),
    (r"(?:cac|moi) not (?:lien )?ke", "not ke"),
    (r"nguyen cung|mot cung", "whole tone"),
    (r"mot loa", "1 loa"),
)
_ALIASES = tuple((re.compile(r"\b(?:" + pattern + r")\b"), term) for pattern, term in _TERMS)


def key(text: str) -> str:
    # Do not drop alterations (C#/Cb), level signs or time signatures.
    normalized = text.replace("♯", "#").replace("♭", "b").replace("−", "-").replace("–", "-").replace("—", "-")
    decomposed = unicodedata.normalize("NFD", normalized)
    if any(not c.isascii() and c not in "Đđ" and not unicodedata.combining(c) for c in decomposed):
        return ""
    words = re.sub(r"\s+", " ", fold(normalized)).strip(" ?!.")
    words = _PREFIX.sub("", _END.sub("", words))
    for pattern, term in _ALIASES:
        words = pattern.sub(term, words)
    return words if len(words.split()) >= 5 else ""


@lru_cache(maxsize=1)
def _directory(prompts: tuple[tuple[str, str, str], ...]) -> dict[str, tuple[str, str] | None]:
    # Cache only catalog metadata, never the incoming question. Ambiguity
    # always defers to the normal retrieval path.
    directory: dict[str, tuple[str, str] | None] = {}
    for sid, section, prompt in prompts:
        phrase = key(prompt)
        if phrase:
            directory[phrase] = None if phrase in directory else (sid, section)
    return directory


def matching_exercise(query: str, catalog: list[dict]) -> tuple[str, str] | None:
    phrase = key(query)
    if not phrase:
        return None
    prompts = tuple((r["id"], r["section"], r["exercise"]["question"])
                    for r in catalog if r.get("exercise"))
    return _directory(prompts).get(phrase)


def _label(text: str) -> str:
    # Ignore Vietnamese tone marks, but preserve symbols, numbers, word
    # order and non-Latin text. A pasted title must match in its entirety.
    original = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    return " ".join("".join(c for c in original if not unicodedata.combining(c)).split())


@lru_cache(maxsize=1)
def _labels(metadata: tuple[tuple[str, str, str], ...]) -> dict[str, tuple[str, str] | None]:
    unique: dict[str, tuple[str, str] | None] = {}
    for sid, section, objective in metadata:
        # Short headings such as "Meter" are ordinary questions. Only
        # numbered chapter names and substantial learning goals are keys.
        labels = []
        if len(objective.split()) >= 5:
            labels.append(objective)
        if re.match(r"^\d+(?:\.\d+)+\s+\S", section):
            labels.append(section)
        for label in set(map(_label, labels)):
            unique[label] = None if label in unique else (sid, section)
    return unique


def matching_label(query: str, catalog: list[dict]) -> tuple[str, str] | None:
    if len(query) > 500 or (len(query.split()) < 5 and not query.lstrip()[:1].isdigit()):
        return None
    metadata = tuple((r["id"], r["section"], r.get("objective", ""))
                     for r in catalog if r.get("exercise"))
    return _labels(metadata).get(_label(query))
