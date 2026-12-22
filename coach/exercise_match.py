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


# Peel off only complete conversational phrases. The unmodified question
# still governs intent, time ranges, software, permissions and ranked search.
_PERSON = r"(?:em|minh|toi)"
_INTRO = re.compile(
    rf"(?:(?:{_PERSON} (?:moi hoc|moi bat dau|la nguoi moi)|"
    rf"(?:cho )?{_PERSON} (?:xin hoi|hoi)|"
    rf"(?:(?:{_PERSON} (?:can|muon)|ban) )?(?:huong dan|giai thich|chi cach)"
    rf"(?: (?:giup |cho )?{_PERSON})?(?: cach)?)"
    r"(?:[,:.!?] *| +))"
)
_OUTRO = re.compile(
    r" (?:thi (?:nen )?bat dau tu dau|voi nhe|voi a|vay a|giup (?:em|minh|toi)(?: voi)?)$"
)


def _request_body(text: str) -> str:
    body = " ".join(unicodedata.normalize("NFC", text).split()).rstrip(" ?!.")
    # Preserve note names and Unicode symbols even where ASCII folding
    # changes the number of characters. Never strip a bare A or an Em chord.
    plain = fold(body)
    if len(plain) != len(body):
        # Symbols such as ♯ and ♭ may disappear from the folded string.
        # Keep their positions while matching the margins, never the notes.
        plain = "".join(fold(c) or "_" for c in body)
        if len(plain) != len(body):
            return text
    while match := _INTRO.match(plain):
        body, plain = body[match.end():], plain[match.end():]
    if body.endswith(" ạ") and not plain.endswith((" voi a", " vay a")):
        body, plain = body[:-2], plain[:-2]
    if match := _OUTRO.search(plain):
        if not body.endswith((" A", " a")) or (body.isascii() and body.endswith(" a")):
            body = body[:match.start()]
    return body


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
    directory = _directory(prompts)
    if phrase in directory:
        return directory[phrase]
    return directory.get(key(_request_body(query)))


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
    labels = _labels(metadata)
    exact = _label(query)
    if exact in labels:
        return labels[exact]
    return labels.get(_label(_request_body(query)))
