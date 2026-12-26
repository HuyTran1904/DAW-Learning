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


_BACKGROUND = re.compile(
    rf"^{_PERSON} (?:la nguoi moi(?: hoc)?|moi (?:bat dau|tap|hoc)(?: hoc)?)"
    r"(?: (?:san xuat am nhac|lam nhac|nhac ly|phoi khi|lam beat))?[.!] +"
)
_EXPLANATION = re.compile(
    r"(?:[.?!] +(?:(?:hay|xin) )?| (?:hay|xin) )(?:giai thich|chi dan|huong dan)"
    rf"(?: (?:de hieu|cu the|don gian|chi tiet))?"
    rf"(?: va cho {_PERSON} (?:mot )?vi du(?: de hieu)?)?(?: nhe| a)?$"
)


def discourse_subject(folded: str) -> str:
    """Ignore a trailing request for examples only when a new subject precedes it.

    For follow-up classification only. The full question still goes through
    evidence, platform, source and time-range checks.
    """
    body = _BACKGROUND.sub("", " ".join(folded.split())).rstrip(" ?!.")
    if match := _EXPLANATION.search(body):
        prefix = body[:match.start()].strip()
        filler = set("em toi minh thay oi nhe a giup duoc khong co the xin ban cho hoi voi".split())
        if set(re.findall(r"\w+", prefix)) - filler:
            return prefix
    return folded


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
    if match := _BACKGROUND.match(plain):
        body, plain = body[match.end():], plain[match.end():]
    if (match := _EXPLANATION.search(plain)) and not body.endswith((" A", " a")):
        body, plain = body[:match.start()], plain[:match.start()]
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


# Only grammatical particles and equivalent phrases may differ. Preserve
# instrument order, quantities, accidentals, units and internal negations.
_WORDING = tuple((re.compile(r"\b(?:" + pattern + r")\b"), replacement) for pattern, replacement in (
    (r"^lam cach nao(?: de)?|^co the|^nen|^muon|^nhung(?= dau hieu)", ""),
    (r"thi phai lam sao$|bang cach nao$|kieu gi$|(?:nhu )?the nao$|ra sao$", ""),
    (r"^khi(?= nghe)|thi|van(?= giu|khong)|se(?= nghe)|dang(?= chinh)|lai(?= dung duoc)", ""),
    (r"nghe khac(?: nhau)?(?: gi)?", "nghe khac"),
    (r"bao cho (?:minh|toi|em) biet|bao biet", "bao"),
    (r"di sau|tre sau|vao sau", "tre sau"),
    (r"to dan|lon dan", "lon dan"),
    (r"doi cho|doi vi tri", "doi vi tri"),
    (r"duoc gui qua|di qua", "di qua"),
    (r"thay doi", "doi"),
    (r"giu duoc|con giu", "giu"),
    (r"de tranh|ma tranh", "tranh"),
    (r"chi o mot|o dung mot", "o mot"),
    (r"not ke nhau|not ke", "not ke"),
    (r"dung whole tone", "whole tone"),
    (r"hay khong$", "khong"),
    (r"phan duoi(?= kick| sample)", "duoi"),
    (r"di cung voi", "di cung"),
    (r"co nhat thiet phai", "co can"),
    (r"phan biet nhip(?= [0-9]+/)", "phan biet"),
))


def _ordered_words(phrase: str) -> tuple[str, ...]:
    for pattern, replacement in _WORDING:
        phrase = pattern.sub(replacement, phrase).strip()
    parts = tuple(phrase.split())
    return parts if len(parts) >= 5 else ()


@lru_cache(maxsize=1)
def _wording_index(prompts: tuple[tuple[str, str, str], ...]) -> dict[tuple[str, ...], tuple[str, str] | None]:
    result: dict[tuple[str, ...], tuple[str, str] | None] = {}
    for sid, section, prompt in prompts:
        words = _ordered_words(key(prompt))
        if words:
            result[words] = None if words in result else (sid, section)
    return result


def matching_exercise(query: str, catalog: list[dict]) -> tuple[str, str] | None:
    phrase = key(query)
    if not phrase:
        return None
    prompts = tuple((r["id"], r["section"], r["exercise"]["question"])
                    for r in catalog if r.get("exercise"))
    directory = _directory(prompts)
    if phrase in directory:
        return directory[phrase]
    phrase = key(_request_body(query))
    if phrase in directory:
        return directory[phrase]
    return _wording_index(prompts).get(_ordered_words(phrase))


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


@lru_cache(maxsize=1)
def _explanations(metadata: tuple[tuple[str, str, str], ...]) -> dict[str, tuple[str, str] | None]:
    unique: dict[str, tuple[str, str] | None] = {}
    for sid, section, body in metadata:
        label = _label(body).rstrip(" .!?")
        if len(label.split()) >= 7:
            unique[label] = None if label in unique else (sid, section)
    return unique


def quoted_explanation(query: str, catalog: list[dict]) -> tuple[str, str] | None:
    """Only the complete text of one card with an explicit request to explain it."""
    if len(query) > 500:
        return None
    text = _BACKGROUND.sub("", _label(query)).rstrip(" .!?")
    body = re.sub(r"^(?:vi sao|tai sao|giai thich(?: (?:giup |cho )?(?:em|minh|toi))?)\s+", "", text)
    body = re.sub(r"(?:[.!?,]\s*| )(?:vi sao|tai sao)(?: vay| the)?(?: a)?$", "", body)
    if body == text:
        return None
    body = body.strip(' "“”').rstrip(" .!?")
    return _explanations(tuple(
        (row["id"], row["section"], row["beginner"])
        for row in catalog if row.get("exercise") and row.get("beginner")
    )).get(body)


def _passage_words(text: str) -> tuple[str, ...]:
    normalized = _label(text.replace("♯", "#").replace("♭", "b"))
    return tuple(re.findall(r"[+-]?\w+[#]*(?:[./:,+-]\d+)*", normalized))


@lru_cache(maxsize=1)
def _passage_index(metadata: tuple[tuple[str, str, str, str], ...]) -> dict[
    tuple[str, ...], list[tuple[tuple[str, ...], tuple[str, str]]]
]:
    # Only index editor-authored lesson cards. Never cache the learner's text.
    index: dict[tuple[str, ...], list[tuple[tuple[str, ...], tuple[str, str]]]] = {}
    for sid, section, objective, beginner in metadata:
        goal = _passage_words(objective)
        words = _passage_words(beginner)
        spans = {goal} if len(goal) >= 5 else set()
        if len(words) >= 7:
            spans.add(words)
            width = min(9, len(words))
            spans.update(words[i:i + width] for i in range(len(words) - width + 1))
        for span in spans:
            index.setdefault(span[:5], []).append((span, (sid, section)))
    return index


def matching_passage(query: str, catalog: list[dict]) -> tuple[str, str] | None:
    """Find a complete goal or a long verbatim excerpt inside a learner question."""
    if len(query) > 500:
        return None
    words = _passage_words(query)
    if len(words) < 5:
        return None
    index = _passage_index(tuple(
        (r["id"], r["section"], r.get("objective", ""), r.get("beginner", ""))
        for r in catalog if r.get("exercise")
    ))
    found: set[tuple[str, str]] = set()
    for i in range(len(words) - 4):
        for span, chapter in index.get(words[i:i + 5], ()):
            end = i + len(span)
            if words[i:end] != span:
                continue
            # "không cần vẽ lại" can be part of the cited explanation.
            # A separate refusal by the learner must block this shortcut.
            outside = " ".join((*words[:i], "|", *words[end:]))
            if not re.search(r"\b(?:khong (?:muon|can|phai|dung|hoi|hoc|thich)|dung hoi|thay vi)\b", outside):
                found.add(chapter)
    return found.pop() if len(found) == 1 else None
