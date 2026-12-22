"""Resolve explicit editor names for instruction lookup, never for audio checks."""
from dataclasses import dataclass
import re

from .intent import action_words, fold

_NAMES = {
    "fl": "FL Studio", "fl studio": "FL Studio", "fruity loops": "FL Studio",
    "ableton": "Ableton Live", "ableton live": "Ableton Live", "live 12": "Ableton Live",
    "audacity": "Audacity",
}
_EDITOR = re.compile(r"\b(?:fl studio|fl|fruity loops|ableton live|ableton|live 12|audacity)\b", re.I)
_EXCLUDE = re.compile(r"\b(?:khong (?:phai |con )?(?:dung |su dung |tren |trong )?|tru )$")
_SWITCH = re.compile(r"\b(?:chuyen sang|chuyen qua|doi sang|gio dung|hien dung|bay gio dung) $")
_COMPARE = re.compile(r"\b(?:so sanh|phan biet|doi chieu|versus|vs|compare|khac nhau)\b")
_EXPORT = re.compile(r"\b(?:xuat|export|render)\b")
_IMPORT = re.compile(r"\b(?:nhap|import|nap|keo vao)\b")
_DESTINATION = re.compile(r"\b(?:sang|qua|vao|de mo (?:trong|bang))$")
_CURRENT = re.compile(r"\b(?:(?:bay )?gio|hien tai|roi)\s+(?:(?:em|toi|minh|muon|sua|chinh|dung) )*(?:trong|vao|tren|o)$")


@dataclass(frozen=True)
class EditorRequest:
    text: str
    choices: tuple[str, ...] = ()
    no_target: bool = False
    project_source: str = ""


def _transfer(question: str, first: re.Match[str], second: re.Match[str]) -> EditorRequest | None:
    """Match one directed step. An export belongs to its source, an import to its destination."""
    before = action_words(question[:first.start()]).strip()
    between = action_words(question[first.end():second.start()]).strip()
    after = action_words(question[second.end():]).strip(" ,.!?")
    if re.search(r"\b(?:hay|hoac|or)\b", between):
        return None
    destination = bool(_DESTINATION.search(between))
    completed = re.search(r"\b(?:da|vua)\b", before + " " + between)
    new_task = re.match(r"(?:bay gio|gio|lam sao|cach|muon|em muon|toi muon)\b", after)
    # An explicitly completed action is context. Keeping it in the lookup
    # would let an old render or MIDI import override the next editing task.
    if (_CURRENT.search(between) and after) or (destination and completed and new_task):
        return EditorRequest(question[second.start():])
    actions = " ".join((before, between, after))
    exporting = _EXPORT.search(actions)
    importing = _IMPORT.search(actions)
    if exporting and importing:
        return None
    if destination:
        if (re.search(r"\b(?:project|du an|flp)\b", actions)
                and not re.search(r"\b(?:wav|mp3|flac|midi|mid|stem|stems|tung kenh)\b", actions)):
            return EditorRequest(question, project_source=_NAMES[first[0].lower()])
        if exporting:
            return EditorRequest(question[:second.start()] + " " + question[second.end():])
        if importing or re.search(r"\btu$", before):
            return EditorRequest(question[:first.start()] + " " + question[first.end():])
    # "Nhập MIDI vào FL từ Ableton" puts the destination first.
    if importing and _DESTINATION.search(before) and re.search(r"\btu$", between):
        return EditorRequest(question[:second.start()] + " " + question[second.end():])
    return None


def editor_request(question: str, choice: str = "") -> EditorRequest:
    """Resolve only explicit workstation names, never plugin aliases or stored preferences."""
    matches = list(_EDITOR.finditer(question))
    names = tuple(dict.fromkeys(_NAMES[m[0].lower()] for m in matches))
    if not names or _COMPARE.search(fold(question)):
        return EditorRequest(question)
    excluded: set[str] = set()
    switched: set[str] = set()
    previous_end = 0
    excluding_list = False
    for match in matches:
        prefix = fold(question[:match.start()])
        name = _NAMES[match[0].lower()]
        joined = fold(question[previous_end:match.start()]).strip() in {"hoac", "va", "hay", "/"}
        excluding_list = bool(_EXCLUDE.search(prefix)) or (excluding_list and joined)
        previous_end = match.end()
        if excluding_list:
            excluded.add(name)
        elif _SWITCH.search(prefix):
            switched.add(name)
    if len(matches) == len(names) == 2 and not excluded:
        if lookup := _transfer(question, matches[0], matches[1]):
            return lookup
    candidates = (switched or set(names)) - excluded
    if not candidates:
        return EditorRequest(question, no_target=True)
    if len(candidates) == 1:
        target = next(iter(candidates))
    elif choice in candidates:
        target = choice
    else:
        return EditorRequest(question, tuple(name for name in names if name in candidates))
    # Only the retrieval text changes. Keep separators, timing, note spellings
    # and the entire original request for the policy and measurement checks.
    return EditorRequest(_EDITOR.sub(lambda m: m[0] if _NAMES[m[0].lower()] == target else " ", question))
