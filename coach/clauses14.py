"""Local Vietnamese speech acts. Keep spelling and attach modifiers to one field."""
from dataclasses import dataclass, replace
import re

from .intent import fold


@dataclass(frozen=True)
class Clause:
    raw: str
    goal: str
    target: str
    field: str
    operation: str
    direction: int
    value: float | None
    unit: str
    scope: str
    forbidden: tuple[str,...]
    preserve: tuple[str,...]
    reference: str
    certainty: str
    start: int = 0
    end: int = 0
    relative: bool = False


def normalized(text: str) -> str:
    words=fold(re.sub(r"\b(?:dùng|đúng)\b","use",text,flags=re.I))
    words=re.sub(r"\b(?:ko|k|hong|khg|khum)\b","khong",words)
    words=re.sub(r"\b(?:veloci ty|veloctiy|velociti|velocty|vel|velocitiy)\b","velocity",words)
    return " ".join(re.sub(r"\bhi[ -]?hats?\b","hi hat",words).split())


def cancelled(raw: str) -> bool:
    # A final global veto cancels the whole turn. A named veto only binds its clause.
    return bool(re.search(
        r"\b(?:(?:dung|khong|khoan) (?:lam|sua|doi|chinh|thay doi)(?: gi)? (?:nua|ca|het)|"
        r"(?:huy|bo|bo qua) (?:het|tat ca|toan bo)|giu nguyen (?:het|tat ca|toan bo|ca hai)|"
        r"huy (?:lenh|yeu cau)(?: vua roi| vua noi| nay| do)?|(?:thoi )?bo di|de y nhu cu)"
        r"(?: (?:nhe|nha|a))?[ .!?]*$",normalized(raw)))


def advice_only(raw: str) -> bool:
    if cancelled(raw):
        return True
    words=normalized(raw).strip(" !?.")
    if re.search(r"\b(?:chua (?:chot|quyet|can sua)|(?:chi |lay |la )?vi du(?! a/b)|"
                 r"(?:dang|con) (?:nghi|dinh|tinh)|nghi den (?:chuyen|viec)|"
                 r"(?:thay|nghi) (?:sao|the nao)|(?:on|hop|duoc|nen|hay|qua) (?:hay )?khong|"
                 r"(?:chi la |la )(?:mot )?(?:phuong an|y tuong|goi y)|chua muon (?:doi|sua|chuyen)|khoan (?:da|doi|sua)|a thoi|"
                 r"hoi thu|chi hoi|tham khao|gia dinh|thoi giu (?:nhu )?cu)\b",words):
        return not ("duoc khong" in words and re.search(r"\b(?:giup|ho|dum|gium|vui long|lam on|cho (?:minh|em|toi) (?:doi|chuyen|tang|giam))\b",words)
                    and not re.search(r"\b(?:chua|vi du|chi hoi|can nhac)\b",words))
    return bool(raw.rstrip().endswith("?") and words.endswith(" khong")
                and not re.search(r"\b(?:giup|ho|dum|gium|vui long|lam on|cho (?:minh|em|toi) (?:doi|chuyen|tang|giam))\b",words))


def correction(raw: str) -> str:
    text=re.split(r"\b(?:chứ không phải|chu khong phai)\b",raw,maxsplit=1,flags=re.I)[0]
    parts=re.split(r"(?:^|[ ,])(?:à nhầm|a nham|nói nhầm|ý tôi là|ý mình là|ý em là)[, ]+",text,flags=re.I)
    return parts[-1].strip(" ,") if parts[-1].strip(" ,") else text


FIELDS={
    "force":r"velocity|luc (?:danh|go|nhan|not|tung not|moi not|hi hat|kick|snare|clap|hat)",
    "length":r"do dai(?: not)?|truong do|note length|keo dai not|rut ngan not|cat ngan not|ngan lai|duoi not",
    "grid":r"grid$",
    "tempo":r"tempo|bpm|toc do",
    "bars":r"so o|\d+ (?:o|bars?)",
    "key":r"giong|key|(?:do|re|mi|fa|sol|la|si|[a-g])(?: thang| giang|#|b)? (?:thu|truong|major|minor)",
    "limiter":r"(?:fruity )?limiter",
    "eq":r"eq|equalizer",
    "swing":r"swing",
    "gain":r"gain",
}
ATTR=re.compile(r"\b(?:"+"|".join(f"(?P<{k}>{v})" for k,v in FIELDS.items())+r")\b")
PART=re.compile(r"(?<!\d)[,;.]|[,.](?!\d)|[;!?]|\b(?:nhưng|nhung|mà|rồi|roi|và|va|chứ|sau đó|đồng thời|(?:còn|con)(?=\s+(?:tăng|tang|giảm|giam|hạ|ha|nâng|nang|giữ|giu)\b))\b",re.I)


def parse(raw: str) -> tuple[Clause,...]:
    if cancelled(raw):
        return ()
    result=[]
    offset=0
    # A shared field may appear before or after the list of drum channels.
    drum_intent=bool(re.search(r"\b(?:velocity|luc (?:danh|go|nhan|kick|snare|clap|hi hat|hat)|"
                               r"(?:manh|nhe) (?:hon|dan))\b",normalized(raw)))
    segments=PART.split(raw)
    if drum_intent:
        segments=[piece for seg in segments for piece in re.split(
            r"\b(?:với|voi|cùng|cung)\s+(?=(?:snare|clap|hi[ -]?hat|hat|kick)\b)",seg,flags=re.I)]
    for part in segments:
        part=part.strip()
        if not part:
            continue
        pos=raw.index(part,offset)
        offset=pos+len(part)
        # Preserve explicitly accented singing before folding "hát" to "hat".
        line=normalized(re.sub(r"\bhát\b","vocal",part,flags=re.I))
        if re.search(r"\b(?:luc|khi|cho|doan) (?:giong|vocal)(?: chinh)? (?:vao|cat len|bat dau)\b",line):
            line=re.sub(r"\bgiong\b","vocal",line)
        # Bare coordinated nouns share the governing action, including a veto.
        if result and result[-1].field=="force" and re.fullmatch(r"(?:hi hat|kick|snare|clap|hat)",line):
            result.append(replace(result[-1],target=line,raw=part,start=pos,end=offset))
            continue
        if (drum_intent or result and result[-1].field in ("force","length")) and re.fullmatch(
                r"(?:giam|ha|nang|tang|lower|increase) (?:dan )?(?:hi hat|kick|clap|snare|hat)",line):
            line+=" velocity" if not result or result[-1].field!="length" else " do dai not"
        # Infer an elided field only in a drum context. A reference to "nó"
        # is resolved below before appending the typed clause.
        drum=re.search(r"\b(?:hi hat|kick|snare|clap|hat)\b",line)
        previous=result[-1] if result else None
        if not ATTR.search(line):
            # A sustained bass or vocal can mask a later drum. Only infer a
            # duration edit when the length expression governs the target.
            if re.search(r"\b(?:(?:rut ngan|cat ngan|keo dai) (?:cho |tieng )?(?:hi hat|kick|snare|clap|hat|no)"
                         r"|(?:hi hat|kick|snare|clap|hat|no) (?:thi )?(?:dai|ngan) hon)\b",line):
                line+=" do dai not"
            elif drum and (re.search(r"\b(?:manh|nhe) (?:hon|dan)\b",line) or
                    drum_intent and re.search(r"\b(?:giu|dung|khoan|de yen|de nguyen|thi sao|thi the nao)\b",line) or
                    previous and previous.field=="force" and re.search(
                        r"\b(?:tang|ha|giam|nang|giu|khoan|dung|khong|de yen)\b",line)):
                line+=" velocity"
            elif re.search(r"\b(?:giu|khoan|dung|khong)\b",line) and re.search(r"\b(?:luoi|grid|vi tri|nhip)\b",line):
                line+=" grid"
        matches=list(ATTR.finditer(line))
        for i,m in enumerate(matches):
            name=m.lastgroup or ""
            if i and matches[i-1].lastgroup==name:
                continue
            start=matches[i-1].end() if i else 0
            stop=matches[i+1].start() if i+1<len(matches) else len(line)
            prefix=line[start:m.start()]
            segment=line[start:stop]
            no=bool(re.search(r"\b(?:khong|chua|tranh|khoan|dung(?! (?:fl|plugin)\b))\b",prefix))
            keep=bool(re.search(r"\b(?:giu(?: nguyen)?|de nguyen|de yen)\b",prefix) or re.search(r"\b(?:giu nguyen|dung doi|khong doi|de yen)\b(?!\s+(?:luoi|nhip|grid|timing|vi tri|phach|cao do)\b)",line[m.end():stop]))
            up=bool(re.search(r"\b(?:tang|keo dai|dai hon|nang|increase|boost|manh hon|manh dan|cao hon|them|day\b.*\blen)\b",segment))
            down=bool(re.search(r"\b(?:giam|rut ngan|cat ngan|ngan lai|ngan hon|ha|decrease|lower|nhe hon|nhe dan|thap hon|bot)\b",segment))
            obj=re.search(r"\b(?:hi hat|kick|snare|clap|bass|hat|vocal)\b",segment)
            num=re.search(r"(?<!\w)(-?\d+(?:[.,]\d+)?)\s*(bpm\b|o\b|bars?\b|db\b|tick\b|%)?",segment)
            if (previous and previous.preserve and not up and not down and
                    not prefix.strip() and name in ("length","force","grid","tempo")):
                keep=True
            operation="avoid" if no else "keep" if keep else "edit"
            goal="explain" if advice_only(raw) else "preview" if re.search(r"nghe thu|thu nghe|nghe tam|phat thu",line) else operation
            target=obj[0] if obj else "notes" if name in ("force","length") else "loop"
            if not obj and previous and name in ("force","length") and re.search(r"\bno\b",line):
                candidates={p.target for p in result if p.field in ("force","length")}
                if len(candidates)==1:
                    target=next(iter(candidates))
            result.append(Clause(part,goal,target,
                name,operation,int(up)-int(down),float(num[1].replace(",",".")) if num and len(num[1])<8 else None,
                (num[2] or "") if num else "", "ramp" if re.search(r"\bdan\b",segment) else "selection",
                (name,) if no else (), (name,) if keep or no else (),
                "previous" if re.search(r"\b(?:cu|truoc|vua|nay|do)\b",line) else "",
                "ambiguous" if up and down else "explicit",pos,offset,
                bool(num and (num[2]=="%" or re.search(r"\b(?:them|bot|by)\b",segment)))))
    return tuple(result)


def movement(text: str,field: str) -> Clause | None:
    return next((item for item in parse(text) if item.field==field and item.operation=="edit"),None)


@dataclass(frozen=True)
class PatternMove:
    moving: str
    held: str
    source: str
    destination: str
    question: str = ""

    def step(self) -> str:
        return (f"Tách riêng {self.moving} từ {self.source} sang {self.destination}, "
                f"giữ {self.held} tại {self.source}. Kiểm vùng trên bản sao, không ghi đè Pattern có nốt.")


def pattern_move(raw: str) -> PatternMove | None:
    line=normalized(correction(raw))
    if (not re.search(r"\b(?:clap|hi hat|hat)\b",line)
            or not re.search(r"\b(?:clap|pattern)\b",line)
            or re.search(r"\b(?:wav|stem)\b",line)):
        return None
    verb=r"\b(?:tach|chuyen|dua|doi rieng)\b"
    if not re.search(verb,line):
        return None
    drum=r"(clap|hi hat|hat|snare|kick)\b"
    def name(s: str) -> str:
        return "hi-hat" if s in ("hat","hi hat") else "Clap" if s=="clap" else s
    moves=re.findall(verb+r"(?: rieng| kenh| phan| tieng| not| cac)* "+drum,line)
    held=re.findall(r"\b(?:giu|khoi|de lai|dung chuyen|dung tach)(?: nguyen| rieng| kenh| not| tieng)* "+drum,line)
    targets=set(map(name,moves))
    keep=set(map(name,held))
    if len(targets)==1 and not keep:
        keep={name(s) for s in re.findall(r"\b"+drum,line)}-targets
    def ask(text: str) -> PatternMove:
        return PatternMove("","","","",text)
    if (len(targets)!=1 or len(keep)!=1 or targets & keep
            or re.search(r"\b(?:dung|khong|khoan)(?: muon)? "+verb,line)
            or re.search(verb+r"(?: rieng)? "+drum+r" (?:va|voi) "+drum,line)):
        return ask("Bạn muốn chuyển tiếng nào và giữ tiếng nào ở Pattern gốc?")
    src,dst=set(),set()
    for m in re.finditer(r"\bpattern *(\d+)\b",line):
        if len(m[1])>3 or not int(m[1]):
            return ask("Bạn kiểm lại số Pattern nguồn và đích trong Channel Rack được không?")
        bag=dst if re.search(r"\b(?:sang|ra|vao|qua|den)\s*$",line[:m.start()]) else src
        bag.add("Pattern "+str(int(m[1])))
    if len(src)>1 or len(dst)>1 or src & dst:
        return ask("Bạn chọn Pattern nguồn và Pattern đích khác nhau nào?")
    return PatternMove(targets.pop(),keep.pop(),next(iter(src),"Pattern hiện tại"),
                       next(iter(dst),"một Pattern trống khác"))
