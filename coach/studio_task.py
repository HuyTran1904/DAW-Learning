"""Separate a production request from a measurement or a music-theory question."""
from dataclasses import dataclass
import re

from .intent import fold,preview_control
from .music_request import Mode,signature,normalize


@dataclass(frozen=True)
class Task:
    action: str
    section: str = ""
    style: str = ""
    key: str = ""
    bars: int | None = None
    meter: str = ""
    mode: Mode = "minor"


def bar_count(text: str) -> int | None:
    match = re.search(r"\b(\d{1,3}|bon|tam|muoi sau)\s*(?:o(?: nhip)?|bars?)\b", normalize(text))
    if not match:
        return None
    return int(match[1]) if match[1].isdigit() else {"bon":4,"tam":8,"muoi sau":16}[match[1]]


def studio_task(raw: str, genre: str = "", daw: str = "") -> Task | None:
    text = " ".join(fold(raw.replace("♯","#").replace("♭","b")).split())
    def has(pattern: str) -> bool:
        return bool(re.search(r"\b(?:"+pattern+r")\b",text))
    if has("ableton|audacity|logic pro|reaper|fl studio [0-9]+|do tu|doan tu|ban mix nay|file nay|tep nay|kiem tra tep|nghe giup|cham bai|tu giay|tai giay|o giay|[0-9]+ giay|lufs|mono|peak|spectrum") or re.search(r"\d+:\d+",text):
        return None
    fl = has("fl studio|fl|piano roll|pianoroll|playlist") or daw=="FL Studio"
    if fl:
        if has("export|xuat|render") and has("khong duoc|khong (?:the )?(?:xuat|export|render)|khong (?:ra|thay|co) (?:file|tep)|bi loi|that bai"):
            if has("trial|ban thu|ban dung thu") or not has("wav|mp3|flac|m4a|ogg"):
                return Task("export-help")
            return Task("render","Song mode · Total Time")
        roll = has("piano roll|pianoroll")
        if not has("pitcher|phan mem khac") and (has("bo chon|huy chon|deselect") or
                (has(r"ctrl\s*\+?\s*a") and has("lo|bo|huy|tat"))):
            if roll and not has("playlist"):
                return Task("clear-roll","Deselect")
            if has("playlist") and not roll:
                return Task("clear-playlist","Time markers")
            return Task("choose-editor-fl")
        if roll and has("to den|chon vung|chon khoang") and not has("bo chon|huy chon"):
            return Task("select","Deselect")
        if roll and has("doi do dai|tang do dai|giam do dai"):
            if has("co (?:lam )?doi do dai|giu nguyen do dai|khong doi do dai") and preview_control(text)==("snap","fl-piano"):
                return None
            return Task("resize-note","Deselect")
        if has("cat|rut ngan|xen") and has("dai|thua|du|rut ngan") and has("thu|ghi|midi|playlist|audio|clip|am thanh"):
            if roll or has("midi"):
                return Task("trim-note","Deselect")
            if has("playlist|clip"):
                return Task("trim-clip","Playlist Slice · Slice")
            if has("file am thanh|tep am thanh|audio"):
                return Task("trim-audio","Playlist Slice · Slice")
            return Task("choose-trim")
        if has("so chi nhip|time signature") and (meter:=re.search(r"\b([1-9]\d?/(?:2|4|8|16))\b",text)) and has("dat|doi|chinh|cai"):
            return Task("meter","Project Time Signature · Set as time signature",meter=meter[1])
    if has("kick") and has("808") and not has("do do|kiem tra|stem|so sanh|am luong|can muc|tu [0-9]+"):
        if has("de len|de kick|lan nhau|chen nhau|chong nhau|che nhau|bi de"):
            return Task("separate","How to write a bassline for trap")
        if has("danh chung|danh cung|vao cung|trung phach"):
            return Task("together","How to write a bassline for trap")
    if has("vocal|giong hat|giong chinh") and has("day hon|lam day|tang do day") and not has("reverb|delay|compressor|khong muon|khong dung"):
        return Task("double","What double tracking sounds like in popular music")
    text = re.sub(r"\b(?:cho (?:em|minh|toi) )?(?:mot )?vi du de hieu\b.*$", "", text)
    style = ""
    for words in (text,fold(genre)):
        if re.search(r"\bneo[ -]?soul\b",words):
            style="Neo-Soul"
        elif re.search(r"\br\s*(?:&|n)\s*b\b",words):
            style="Pop R&B" if "pop" in words else "R&B"
        elif re.search(r"\btrap\b",words):
            style="Trap"
        elif re.search(r"\bballad\b",words):
            style="Pop Ballad"
        elif re.search(r"\bpop\b",words):
            style="Modern Pop"
        if style:
            break
    if fl and re.fullmatch(
        r"(?:(?:em|toi|minh) )?(?:chua biet gi|moi bat dau|moi hoc|chua tung lam nhac)"
        r"(?: ve (?:lam nhac|san xuat am nhac|fl studio))?(?:[, .]+(?:nen )?bat dau tu dau)?[.!? ]*",text
    ):
        return Task("project","Time markers",style or "đầu tiên")
    if style and has("tu dau den cuoi|tu dau toi cuoi|tu con so 0|em chua biet gi|tu du an trong"):
        return Task("project","Time markers",style)
    count = bar_count(text)
    if has("nhip thu|o thu|[0-9]+ hop am|(?!4/4\\b)[0-9]+/[0-9]+|phan bo|xa nhau|gan nhau|voicing|thoang|giu nguyen|chong cac not|xep|gian cac not|chia not|nhan doi|doi the|dao be|di muot|nhay xa|chuyen em|topline|giai dieu tren|co san|dan be|voice leading"):
        return None
    if (has("vong hop am|chord progression") and (count or style) or
        (style and (has("hop am") and (count or has("vong|viet|goi y|cho (?:em|minh|toi|mot)|tao hop am|lam hop am")) or count and has("vong|viet|lam|goi y|cho|tao|bat dau") or re.search(r"\b[A-G][#b]?m\s*$",raw)))) and not has(
            "muon tu|muon hop am (?:tu|ngoai)|vong bac|giai thich|la gi|phan tich|dao|tai sao|vi sao|borrow|thay the|khong muon|khong viet"):
        key,mode=signature(raw)
        if re.search(r"\b[A-G](?:#|b)?(?:maj|m)?\d",raw,re.I) or not key and has("thang|giang"):
            return None
        return Task("compose","The Best-Seller Progression",style,key,count,mode=mode or "minor")
    return None
