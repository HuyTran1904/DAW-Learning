"""Interpret written note names and chord recipes strictly as retrieval hints."""
from dataclasses import dataclass
import re
import unicodedata

from .intent import fold

_NOTES={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
_ALTER={"":0,"b":-1,"#":1}
_SYMBOL=re.compile(r"(?<![\w:/])([A-G])([#b]?)(maj9|m9|9|maj7|m7|7|sus[24]|m|dim|aug)?(?:/([A-G])([b#]?))?(?![\w:/])")
_ROMAN=re.compile(r"\b(?:i{1,3}|iv|v|vi{1,2})(?:maj7|7)?\b",re.I)


@dataclass(frozen=True)
class Symbol:
    root:int
    quality:str
    inversion:bool


def _read(text:str) -> list[Symbol]:
    result=[]
    for m in _SYMBOL.finditer(text):
        # Vietnamese first-person pronoun before a verb, not E minor.
        if m[0]=="Em" and re.match(r"\s+(?:muon|can|xin|hoi|dang|vua|moi|tap|bam|choi|chua|khong|thay|thich|hoc|la nguoi)\b",fold(text[m.end():])):
            continue
        if m[0]=="B" and text[:m.start()].endswith("R&"):
            continue
        root=_NOTES[m[1]]+_ALTER[m[2]]
        result.append(Symbol(root%12,m[3] or "",bool(m[4])))
    return result


def _match(chords:list[Symbol],positions:list[int],allowed:list[set[str]]) -> bool:
    if len(chords)!=len(positions):
        return False
    return all((c.root-chords[0].root)%12==step and c.quality in options
               for c,step,options in zip(chords,positions,allowed))


# Read written pitches only to select a lesson. Do not infer the key or
# harmonic function of a recording from the pitch names in a question.
_SOLFEGE=dict(zip(("do","re","mi","fa","sol","la","si"),"CDEFGAB",strict=True))
_SPOKEN=re.compile(r"(?<![\w:/])([Đđ]ô|[Rr]ê|[Mm]i|[Ff]a|[Ss]ol|[Ll]a|[Ss]i|Do|Re)"
                   r"(?:\s+(thăng|giáng|thang|giang)|([#b]))?(?![\w:/])")
_NAMED_CHORD=re.compile(r"\b(do|re|mi|fa|sol|la|si|[a-g]) (truong bay|truong 7|bay|7|major|minor)\b")


def note_names(text:str) -> tuple[str,...]:
    """Keep letters and accidentals, including enharmonic spellings."""
    text=text.replace("♯","#").replace("♭","b")
    spoken=[m for m in _SPOKEN.finditer(text)
            if not (m[0]=="la" and re.match(r"\s+(?:hop am|quang|gi|bao nhieu|may|mot|dao|the dao|tang|giam)\b",text[m.end():]))]
    if len(spoken)>=2:
        return tuple(_SOLFEGE[fold(m[1])]+({"thang":"#","giang":"b"}.get(fold(m[2] or ""),m[3] or ""))
                     for m in spoken)
    return tuple(m[1]+m[2] for m in _SYMBOL.finditer(text) if not m[3] and not m[4])


_SPOKEN_TRIAD = re.compile(
    r"\b(do|re|mi|fa|sol|la|si)(?:\s+(thang|giang)|([#b]))?\s+(truong|thu)\b"
)


def _spoken_progression(text: str) -> list[Symbol]:
    """Read a contiguous progression, excluding lists of alternative keys."""
    plain = fold(text)
    names = list(_SPOKEN_TRIAD.finditer(plain))
    if len(names) < 3 or any(
        not re.fullmatch(r"[\s,;|./>-]+", plain[a.end():b.start()])
        for a, b in zip(names, names[1:])
    ):
        return []
    result = []
    for m in names:
        accidental = {"thang": "#", "giang": "b"}.get(m[2], m[3] or "")
        pitch = _NOTES[_SOLFEGE[m[1]]] + _ALTER[accidental]
        result.append(Symbol(pitch % 12, "m" if m[4] == "thu" else "", False))
    return result


@dataclass(frozen=True)
class MelodicLine:
    names: tuple[str, ...]
    midi: tuple[int, ...]
    returning: bool

    @property
    def topic(self) -> str:
        return "ref-line-" + "-".join(self.names).lower().replace("#", "s")

    @property
    def source(self) -> str:
        return "mt-neighbortones" if self.returning else "mt-passingtones"

    @property
    def labels(self) -> list[str]:
        return [name.replace("b", "♭").replace("#", "♯") +
                str((pitch - _NOTES[name[0]] - _ALTER[name[1:]]) // 12 - 1)
                for name, pitch in zip(self.names, self.midi, strict=True)]


def _line(names: tuple[str, ...]) -> MelodicLine | None:
    """Require two consecutive diatonic steps and respect accidentals at octave boundaries."""
    if len(names) != 3:
        return None
    raw = [_NOTES[n[0]] + _ALTER[n[1:]] for n in names]
    pitches = [60 + raw[0]]
    for i in (1, 2):
        direction = ("CDEFGAB".index(names[i][0]) - "CDEFGAB".index(names[i-1][0])) % 7
        if direction not in (1, 6):
            return None
        sign = 1 if direction == 1 else -1
        span = (raw[i] - raw[i-1]) * sign % 12
        if span not in (1, 2):
            return None
        pitches.append(pitches[-1] + sign * span)
    if names[0][0] == names[-1][0] and names[0] != names[-1]:
        return None
    return MelodicLine(names, tuple(pitches), names[0] == names[-1])


def read_line(text: str) -> MelodicLine | None:
    # Isolate the melody from a repeated question about its middle note
    # or a named accompaniment. Do not infer any notes from the harmony.
    plain = fold(text)
    passing = re.search(r"\bqua\b.+\b(?:den|toi)\b", plain)
    returning = re.search(r"\b(?:tro ve|quay lai|ve lai|tro lai|quay (?:ngay )?ve)\b", plain)
    if not (passing or returning):
        return None
    phrase = re.split(r"\b(?:trên nền|tren nen|trên hợp âm|tren hop am|trên chord|trong hợp âm|trong hop am|thì|thi)\b",
                      text.replace("♯", "#").replace("♭", "b"), maxsplit=1, flags=re.I)[0]
    line = _line(note_names(phrase))
    if not line or not (returning if line.returning else passing):
        return None
    if re.search(r"\b(?:quang tam|octave|khong phai|khong qua|khong quay)\b", plain):
        return None
    return line


def recall_line(key: str) -> MelodicLine | None:
    match = re.fullmatch(r"ref-line-([a-g][sb]?(?:-[a-g][sb]?){2})", key)
    if not match:
        return None
    names = tuple(n[0].upper() + n[1:].replace("s", "#") for n in match[1].split("-"))
    return _line(names)


def written_pitch_topics(text:str, query:str) -> set[str]:
    """Recognize a notated example in any key, including Vietnamese fixed do."""
    inversion = re.search(r"\b(?:the dao|dao may|dao thu|dao mot|dao hai|dao [12])\b", query)
    # Lowercase do/re are also common Vietnamese words. Only interpret these
    # spellings inside an explicit inversion, interval, or list of roots.
    spelled = re.sub(r"\b(do|re)\b", lambda m: m[0].title(), text) if inversion else text
    if " thang " in query or " giang " in query:
        spelled = re.sub(r"\b(?:do|re)(?= (?:thang|giang)\b)", lambda m: m[0].title(), spelled)
    if " goc " in query and " chuoi " in query:
        spelled = re.sub(r"\b((?:qua|tu|roi|va) )(do|re)\b",
                         lambda m: m[1] + m[2].title(), spelled)
    if " quang " in query or " khoang tu " in query:
        spelled = re.sub(r"\b((?:len|xuong|den|toi) )(do|re)\b",
                         lambda m: m[1] + m[2].title(), spelled)
        spelled = re.sub(r"\b(tu )(do|re)(?= (?:len|xuong|den|toi)\b)",
                         lambda m: m[1] + m[2].title(), spelled)
    spellings = note_names(spelled)
    pitches=[(_NOTES[n[0]]+_ALTER[n[1:]])%12 for n in spellings]
    names=list(_NAMED_CHORD.finditer(query))
    if len(names)==2 and names[0][1]==names[1][1]:
        qualities={m[2] for m in names}
        if qualities=={"major","minor"} and " not " in query:
            return {"Introduction to Triads"}
        if qualities & {"truong bay","truong 7"} and qualities & {"bay","7"}:
            return {"Introduction to Seventh Chords"}
    if len(pitches)<2:
        return set()
    first=pitches[0]
    offsets=tuple((pitch-first)%12 for pitch in pitches)
    if (len(pitches) >= 4 and " goc " in query
            and all((a - b) % 12 == 7 for a, b in zip(pitches, pitches[1:]))):
        return {"The Circle of Fifths Progression"}
    if len(pitches) == 4 and offsets == (0, 6, 0, 6) and " quang " in query:
        return {"Augmented and Diminished Intervals"}
    # Two identical spellings cannot establish enharmonic equivalence.
    # In accentless prose two occurrences of "la" may just mean "is".
    if len(pitches)==2 and spellings[0] != spellings[1] and offsets[1]==0 and re.search(
            r"\b(?:cung phim|cung mot phim|dong am|cung cao do|giong nhau|hai ten)\b",query):
        return {"Enharmonic Notes"}
    # Vietnamese "cùng" (same) and "cũng" (also) are not the interval unit "cung".
    interval_query = re.sub(r"\b(?:cùng|cũng)\b", " ", text, flags=re.I)
    if len(pitches)==2 and re.search(r"\b(?:quang|ban am|cung|khoang tu|cach nhau|may bac)\b",fold(interval_query)):
        if " dao " in query:
            return {"Inversion of Intervals Explained"}
        if offsets[1]==6:
            return {"Augmented and Diminished Intervals"}
        return {"Introduction to Intervals"}
    if inversion and len(set(pitches)) == 3:
        # A learner may repeat one of the three names to specify the bass.
        for root in set(pitches):
            intervals = sorted({(p - root) % 12 for p in pitches})
            if intervals in ([0, 3, 6], [0, 3, 7], [0, 4, 7], [0, 4, 8]):
                return {"Inverted Triads"}
    if line := read_line(text):
        return {"Neighbor Tones" if line.returning else "Passing Tones"}
    if len(pitches)==3 and offsets[1] in {3,4,8,9} and offsets[2] in {1,2,10,11} and re.search(
            r"\b(?:o giua|ghe|di qua|chen)\b",query) and (offsets[1]<6)==(offsets[2]<6):
        return {"Passing Tones"}
    if len(pitches) in (3,4,6,8) and (len(pitches)>4 or re.search(
            r"\b(?:hop am|chord|bo ba|ba not|bam|chong)\b",query)):
        size=len(pitches) if len(pitches)<5 else len(pitches)//2
        def stack(notes:tuple[int,...]) -> bool:
            return notes[:3] in {(0,3,6),(0,3,7),(0,4,7),(0,4,8)} and (
                len(notes)==3 or notes[3] in {9,10,11})
        if stack(offsets[:size]) and (size==len(pitches) or stack(offsets[size:])):
            return {"Introduction to Triads" if size==3 else "Introduction to Seventh Chords"}
    return set()


# Require an explicit extension. A single digit (C6) can denote a pitch register.
_THIRTEEN = re.compile(r"(?<![\w:/])([A-G])([b#]?)(maj|m)?13(?![\w:/]|\.\w)", re.I)
_DOMINANT = re.compile(
    r"(?<![\w:/])([A-G])([b#]?)7(?:alt|\s*\(\s*([b#][59])\s*\)|\s*((?-i:[b#])[59]))(?![\w:/]|\.\w)",
    re.I,
)


def _spell(root: str, degree: int, semitones: int) -> str:
    """Preserve diatonic spelling, including double accidentals on altered degrees."""
    letters = "CDEFGAB"
    letter = letters[(letters.index(root[0]) + degree - 1) % 7]
    target = _NOTES[root[0]] + _ALTER[root[1:]] + semitones
    delta = (target - _NOTES[letter] + 6) % 12 - 6
    return letter + "♯" * max(0, delta) + "♭" * max(0, -delta)


@dataclass(frozen=True)
class ChordExample:
    symbol: str
    root: int
    first: str
    second: str
    before: str
    after: str
    offset: int
    change: int
    common: tuple[int, ...]
    instruction: str

    @property
    def adds_seventh(self) -> bool:
        return self.change == 0


def written_example(text: str, source: str) -> ChordExample | None:
    """Resolve a single explicit alteration or 13th from the selected chapter."""
    if source not in {"mtlab-altered", "mtlab-symbols"}:
        return None
    text = text.replace("♭", "b").replace("♯", "#")
    dominant = list(_DOMINANT.finditer(text))
    extension = list(_THIRTEEN.finditer(text))
    if len(dominant) + len(extension) != 1 or bool(dominant) != (source == "mtlab-altered"):
        return None
    match = (dominant or extension)[0]
    root = match[1].upper() + match[2].lower()
    name = _spell(root, 1, 0)
    midi = 48 + (_NOTES[root[0]] + _ALTER[root[1:]]) % 12
    if dominant:
        change = match[3] or match[4]
        if not change:  # alt does not specify a pitch
            return None
        degree = int(change[1])
        natural = 7 if degree == 5 else 14
        direction = _ALTER[change[0].lower()]
        before = _spell(root, degree, natural)
        after = _spell(root, degree, natural + direction)
        written = name + "7" + ("♭" if direction < 0 else "♯") + str(degree)
        verb, move = ("hạ", "xuống") if direction < 0 else ("nâng", "lên")
        instruction = (f"Với {written}, {verb} bậc {degree} từ {before} {move} {after} "
                       f"nửa cung. Giữ {_spell(root, 3, 4)} và {_spell(root, 7, 10)} rồi thử lại.")
        # A fifth alteration replaces the fifth. A ninth leaves it untouched.
        common = (0, 4, 10) if degree == 5 else (0, 4, 7, 10)
        return ChordExample(written, midi, name + ("7" if degree == 5 else "9"), written,
                            before, after, natural, direction, common, instruction)
    quality = "maj" if match[3] == "M" else (match[3] or "").lower()
    seventh = 11 if quality == "maj" else 10
    added = _spell(root, 7, seventh)
    high = _spell(root, 13, 21)
    written = name + quality + "13"
    instruction = (f"Với {written}, thử giữ bậc 13 là {high} rồi bật và tắt bậc bảy {added}.")
    return ChordExample(written, midi, name + ("m6" if quality == "m" else "6"), written,
                        high, added, seventh, 0, (0, 3 if quality == "m" else 4, 7, 21), instruction)


def symbol_exercise(text: str, source: str) -> str:
    example = written_example(text, source)
    return example.instruction if example else ""


# A lower-case "em" can be a pronoun and "am" a Vietnamese word.
# Restore the root letters only inside a progression or a written chord
# whose quality suffix is unambiguous. Keep the question itself untouched.
_LOWER_SYMBOL = r"[a-g][#b]?(?:maj[79]|m[79]|sus[24]|dim|aug|m|[79])?"
_SEQUENCE = re.compile(
    rf"(?<![\w:/]){_LOWER_SYMBOL}(?:(?:[\s,;|→–>-]+(?:(?:roi|sang|ve|den|toi)\s+)*)"
    rf"{_LOWER_SYMBOL}(?![\w:/])){{2,}}"
)
_EXTENDED = re.compile(r"(?<![\w:/])[a-g][#b]?(?:maj[79]|m[79]|sus[24]|dim|aug)(?![\w:/])")


def _written_symbols(text: str) -> str:
    def capitalize(match: re.Match[str]) -> str:
        return re.sub(r"\b[a-g](?=[#b]?(?:maj[79]|m[79]|sus[24]|dim|aug|m|[79])?\b)",
                      lambda root: root[0].upper(), match[0])

    words = fold(text)
    if re.search(r"\b(?:vong|chuoi|hop am|chords?|tien trinh|progression|jazz|gam thu|giong thu)\b", words) or _EXTENDED.search(text):
        text = _SEQUENCE.sub(capitalize, text)
    if re.search(r"\b(?:ky hieu|bam phim|bam nhung phim|hop am)\b", words):
        text = re.sub(r"(?<![\w:/])[a-g][#b]?[79](?![\w:/])", capitalize, text)
    if re.search(r"\b(?:thu tu nhien|gam thu|giong thu|am giai thu)\b", words):
        # A labelled minor-key question may contain only two chords.
        # Require a connecting word so an isolated pronoun stays untouched.
        text = re.sub(r"\b[a-g][#b]?7?\s+(?:roi|sang|ve|den|toi)\s+[a-g][#b]?m\b", capitalize, text)
    return _EXTENDED.sub(lambda m: m[0][0].upper() + m[0][1:], text)


_MINOR_KEYS = ("Ab", "Eb", "Bb", "F", "C", "G", "D", "A", "E", "B", "F#", "C#", "G#", "D#", "A#")


def minor_dominant_key(text: str) -> str | None:
    """Return the tonic only for a written v/V comparison in one named minor key."""
    text = text.replace("♯", "#").replace("♭", "b")
    keys = re.findall(
        r"\b(?:giong|gam|dieu|am giai) (do|re|mi|fa|sol|la|si|[a-g])"
        r"(?: (thang|giang)|([b#]))? (?:thu|minor)\b", fold(text)
    )
    if len(keys) != 1:
        return None
    note, accidental, sign = keys[0]
    tonic = _SOLFEGE.get(note, note.upper()) + {"thang": "#", "giang": "b"}.get(accidental, sign)
    if tonic not in _MINOR_KEYS:
        return None
    # The next key on the circle of fifths spells V, including its accidental.
    dominant = (_MINOR_KEYS + ("E#",))[_MINOR_KEYS.index(tonic) + 1]
    # Restrict lower-case note names to an explicit contrast. In
    # particular, do not take an introductory Vietnamese "Em" for Em.
    token = re.escape(dominant.lower())
    pair = rf"(?<![\w:/])({token}m?)\s+(thay (?:cho|vi)|hay|khac|va|voi)\s+({token}m?)(?![\w:/])"
    plain = fold(text)
    if match := re.search(pair, plain):
        if {match[1], match[3]} == {dominant.lower(), dominant.lower() + "m"}:
            # Folded accented words like "âm" must not be read as Am.
            original = unicodedata.normalize("NFC", text)
            if len(original) == len(plain) and all(original[a:b].isascii() for a, b in (
                    match.span(1), match.span(3))):
                for group in (3, 1):
                    i = match.start(group)
                    text = text[:i] + text[i].upper() + text[i + 1:]
    matches = []
    for symbol in _SYMBOL.finditer(text):
        if symbol[0] == "Em" and re.match(r"\s+(?:la nguoi|muon|can|hoi|dang|nghe|vua|chua|dung|hoc|thay rang)\b",
                                            fold(text[symbol.end():])):
            continue
        name = symbol[1] + symbol[2]
        if name == tonic and symbol[3] in (None, "m"):
            continue
        if name != dominant or symbol[4]:
            return None
        matches.append(symbol[3])
    if len(matches) != 2 or set(matches) != {None, "m"}:
        return None
    return tonic


def recalled_minor_key(topic: str) -> str | None:
    return next((key for key in _MINOR_KEYS if topic == "ref-minor-" + key.lower().replace("#", "s")), None)


def chord_topics(text:str) -> set[str]:
    text=text.replace("♯","#").replace("♭","b")
    query=" "+re.sub(r"[^a-z0-9]+"," ",fold(text))+" "
    def has(*phrases:str) -> bool:
        return any(" "+phrase+" " in query for phrase in phrases)
    result:set[str]=set()
    registers=re.findall(r"(?<![\w:/])([A-G])(?:#|b)?([0-9])(?![\w:/])",text)
    if len(registers)>=2 and (has("octave","quang tam","doi so","ten not","so dang sau") or
            any(a=="B" and b=="C" and int(y)==int(x)+1
                for (a,x),(b,y) in zip(registers,registers[1:]))):
        return {"Octave Registers"}
    if _THIRTEEN.search(text):
        return {"Chord Symbol Specifics"}
    if _DOMINANT.search(text):
        return {"Altered Dominant Seventh Chords"}
    if minor_dominant_key(text):
        return {"Diatonic Chords in Minor"}
    symbols=_read(_written_symbols(text)) or _spoken_progression(text)
    roman_text=re.sub(r"\bvi du\b"," ",text, flags=re.I)
    roman=[re.sub(r"(?:maj)?7$","",m[0].lower()) for m in _ROMAN.finditer(roman_text)]
    if roman==["ii","v","i"]:
        result.add("Shorter Progressions from the Circle of Fifths")
    if roman==["i","v","vi","iv"]:
        result.add("The Best-Seller Progression")
    if has("ket","ket thuc","cadence") and "i" in roman and ("v" in roman or "iv" in roman):
        result.add("Cadences")
    major={"","maj7"}
    minor={"m","m7"}
    dominant={"","7"}
    if roman == ["iii", "vi", "ii", "v"] or _match(
            symbols, [0, 5, 10, 3], [minor, minor, minor, {"7"}]):
        result.add("Standard Chord Progressions")
    if _match(symbols,[0,5,10],[minor,dominant,major]):
        result.add("Shorter Progressions from the Circle of Fifths")
    if _match(symbols,[0,7,9,5],[major,dominant,minor,major]):
        result.add("The Best-Seller Progression")
    if _match(symbols,[0,10,8,10],[minor,major,major,major]):
        result.add("The i–VII–VI–VII Progression")
    if len(symbols)>=4 and all((a.root-b.root)%12==7 for a,b in zip(symbols,symbols[1:])):
        result.add("The Circle of Fifths Progression")
    # A written major V resolving to a minor tonic can introduce a
    # raised leading tone. Do not assume a specific key from a WAV.
    if (len(symbols) == 2 and symbols[0].quality in dominant and symbols[1].quality in minor
            and (symbols[0].root - symbols[1].root) % 12 == 7
            and has("thu tu nhien", "gam thu", "giong thu", "am giai thu")):
        result.add("Diatonic Chords in Minor")
    # A full progression takes precedence over any smaller run of natural notes.
    if not result and not any(c.inversion for c in symbols):
        result.update(written_pitch_topics(text,query))
    if result or not symbols:
        return result
    if any(c.inversion for c in symbols):
        result.add("Inverted Triads")
    if any(c.quality.startswith("sus") for c in symbols):
        result.add('Simple "Sus" Chords')
    if len(symbols)==2 and symbols[0].root==symbols[1].root and {c.quality for c in symbols}=={"","m"}:
        result.add("Introduction to Triads")
    if len(symbols)>=2:
        first=symbols[0]
        if first.quality in minor and any((c.root-first.root)%12==7 and c.quality in dominant for c in symbols[1:]) and has("thay","vi sao","giong thu","gam thu","trong"):
            result.add("Diatonic Chords in Minor")
        if first.quality in major and any((c.root-first.root)%12==5 and c.quality in minor for c in symbols[1:]) and has("muon","vay","cung chu"):
            result.add("Mode Mixture")
        if has("quang","ban cung") and any((c.root-first.root)%12==6 for c in symbols[1:]):
            result.add("Augmented and Diminished Intervals")
        elif has("khoang cach","cach nhau","quang may","may bac") and all(not c.quality for c in symbols):
            result.add("Introduction to Intervals")
    if any(c.quality.endswith("9") for c in symbols):
        result.add("How to Write Jazz Chords" if has("viet","xep","dung","thanh lap","bam nhung not","bam nhung am","bam nhung phim","bam phim nao","cac phim nao") else "Jazz Chord Basics")
    elif not result and len(symbols)==2 and symbols[0].root==symbols[1].root and any(c.quality.endswith("7") for c in symbols):
        result.add("Introduction to Seventh Chords")
    return result

NINTH_CHAPTERS = frozenset({"mt-howtowritejazzchords", "mt-jazzchordbasics"})
_EXTENDED_PAIR = re.compile(r"(?<![\w:/])([A-G])([#b]?)(maj|m)?([79])(?![\w:/#]|\.\w)", re.I)


@dataclass(frozen=True)
class Ninth:
    name: str
    notes: tuple[str, ...]
    midi: tuple[int, ...]


def ninth_chord(text: str, source: str) -> Ninth | None:
    """Spell one ninth, optionally paired with its own seventh, in root position."""
    if source not in NINTH_CHAPTERS:
        return None
    text = text.replace("♯", "#").replace("♭", "b")
    matches = list(_EXTENDED_PAIR.finditer(text))
    if not matches or len(matches) > 2 or _DOMINANT.search(text) or _THIRTEEN.search(text):
        return None
    if sorted(m[4] for m in matches) not in (["9"], ["7", "9"]):
        return None
    if any(m[3] == "M" for m in matches):  # M9 is distinct from m9.
        return None
    names = {(m[1].upper() + m[2].lower(), (m[3] or "").lower()) for m in matches}
    if len(names) != 1:
        return None
    root, quality = names.pop()
    offsets = (0, 3 if quality == "m" else 4, 7, 11 if quality == "maj" else 10, 14)
    notes = tuple(_spell(root, degree, half_steps)
                  for degree, half_steps in zip((1, 3, 5, 7, 9), offsets, strict=True))
    base = 48 + (_NOTES[root[0]] + _ALTER[root[1:]]) % 12
    return Ninth(notes[0] + quality + "9", notes, tuple(base + i for i in offsets))
