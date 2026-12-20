"""Interpret written note names and chord recipes strictly as retrieval hints."""
from dataclasses import dataclass
import re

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
        root=_NOTES[m[1]]+_ALTER[m[2]]
        result.append(Symbol(root%12,m[3] or "",bool(m[4])))
    return result


def _match(chords:list[Symbol],positions:list[int],allowed:list[set[str]]) -> bool:
    if len(chords)!=len(positions):
        return False
    return all((c.root-chords[0].root)%12==step and c.quality in options
               for c,step,options in zip(chords,positions,allowed))


def chord_topics(text:str) -> set[str]:
    text=text.replace("♯","#").replace("♭","b")
    query=" "+re.sub(r"[^a-z0-9]+"," ",fold(text))+" "
    def has(*phrases:str) -> bool:
        return any(" "+phrase+" " in query for phrase in phrases)
    result:set[str]=set()
    symbols=_read(text)
    roman=[re.sub(r"(?:maj)?7$","",m[0].lower()) for m in _ROMAN.finditer(text)]
    if roman==["ii","v","i"]:
        result.add("Shorter Progressions from the Circle of Fifths")
    if roman==["i","v","vi","iv"]:
        result.add("The Best-Seller Progression")
    if has("ket","ket thuc","cadence") and "i" in roman and ("v" in roman or "iv" in roman):
        result.add("Cadences")
    if not symbols:
        return result
    major={"","maj7"}
    minor={"m","m7"}
    dominant={"","7"}
    if _match(symbols,[0,5,10],[minor,dominant,major]):
        result.add("Shorter Progressions from the Circle of Fifths")
    if _match(symbols,[0,7,9,5],[major,dominant,minor,major]):
        result.add("The Best-Seller Progression")
    if _match(symbols,[0,10,8,10],[minor,major,major,major]):
        result.add("The i–VII–VI–VII Progression")
    if len(symbols)>=4 and all((a.root-b.root)%12==7 for a,b in zip(symbols,symbols[1:])):
        result.add("The Circle of Fifths Progression")
    if result:
        return result
    if any(c.inversion for c in symbols):
        result.add("Inverted Triads")
    if any(c.quality.startswith("sus") for c in symbols):
        result.add('Simple "Sus" Chords')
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
        result.add("How to Write Jazz Chords" if has("viet","xep not","dung","thanh lap") else "Jazz Chord Basics")
    elif not result and len(symbols)==2 and symbols[0].root==symbols[1].root and any(c.quality.endswith("7") for c in symbols):
        result.add("Introduction to Seventh Chords")
    return result
