"""Resolve explicit editor names for instruction lookup, never for audio checks."""
from dataclasses import dataclass
import re

from .intent import fold

_NAMES = {
    "fl": "FL Studio", "fl studio": "FL Studio", "fruity loops": "FL Studio",
    "ableton": "Ableton Live", "ableton live": "Ableton Live", "live 12": "Ableton Live",
    "audacity": "Audacity",
}
_EDITOR = re.compile(r"\b(?:fl studio|fl|fruity loops|ableton live|ableton|live 12|audacity)\b", re.I)
_EXCLUDE = re.compile(r"\b(?:khong (?:phai |con )?(?:dung |su dung |tren |trong )?|tru )$")
_SWITCH = re.compile(r"\b(?:chuyen sang|chuyen qua|doi sang|gio dung|hien dung|bay gio dung) $")
_COMPARE = re.compile(r"\b(?:so sanh|phan biet|doi chieu|versus|vs|compare|khac nhau)\b")


@dataclass(frozen=True)
class EditorRequest:
    text: str
    choices: tuple[str, ...] = ()
    no_target: bool = False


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
