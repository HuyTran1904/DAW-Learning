"""Small, versioned teaching graph. Only original editorial notes are indexed."""
from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import hybrid, knowledge as kb
from .intent import fold
from .rubric75 import GOOD

VERSION = "12.0.1"
DATA = Path(__file__).parent / "depth91"


@dataclass(frozen=True)
class Route:
    sid: str
    lesson: str
    when: str
    hypothesis: str
    exception: str
    check: str
    rubric: str = ""


ROUTES = {
    "low": Route("trap-potila","P03.04","Khi kick và bass cùng vào",
        "Đầu kick có thể bị bass che.", "Nếu tắt bass mà kick vẫn mờ, hãy kiểm chính tiếng kick.",
        "Tắt rồi bật bass cùng một ô, giữ mức kick. Đầu kick có rõ hơn khi bớt bass không?"),
    "route": Route("fl-mixer","I06.05","Khi có hai nguồn riêng",
        "Hai tiếng có thể đi chung một đường Mixer.", "Với một bản stereo đã gộp, cần xin hai stem cùng mốc.",
        "Tắt từng Insert. Có đúng một tiếng biến mất trong khi tiếng kia giữ nguyên mức không?"),
    "duck": Route("fl-duck","I06.05","Khi muốn bass lùi theo kick",
        "Nén sidechain cho kick điều khiển mức bass.", "Nén cả Master có thể kéo cả bài xuống.",
        "Tắt rồi bật nén. Bass có trở lại trước cú kick tiếp theo mà giọng không hụt theo không?"),
    "swing": Route("fl-swing-mix","I02.10","Khi chỉnh độ nhún từng kênh",
        "Hi-hat có thể giữ độ nhún trong khi kênh khác đánh thẳng.", "Swing có chủ đích không phải lỗi lệch nhịp.",
        "Lặp cùng ô trước và sau khi giảm đáp ứng của một kênh. Nghe hi-hat so với cú đầu ô.","hats"),
    "grid": Route("fl-piano","F04.04","Khi kiểm điểm vào MIDI",
        "Đầu nốt có thể nằm sau vạch phách.", "Điểm đặt nốt chưa cho biết âm thanh bật lên lúc nào.",
        "Phóng to Piano roll, so đầu nốt với vạch rồi nghe cùng click. Độ trễ có đều không?","hats"),
    "quant": Route("fl-quant","F04.04","Khi muốn căn giờ vào nốt",
        "Quantize kéo nốt về mốc thời gian.", "Kéo hết về lưới có thể làm mất độ lơi.",
        "Giảm Start time trên bản sao. Nhát vấp đã gọn mà câu còn tự nhiên không?","hats"),
    "zone": Route("fl-quant-zone","F04.04","Khi chọn phạm vi nốt sẽ dịch",
        "Sensitivity giới hạn những nốt chịu tác động.", "Đừng nhầm vùng tác động với độ dịch.",
        "Hoàn tác, so một nốt gần và một nốt xa vạch. Nốt nào đổi vị trí trước?","hats"),
    "eq": Route("fl-peq2","I05.06","Khi so màu âm",
        "EQ là bộ cân bằng âm sắc, giúp tăng hoặc giảm từng vùng tần số.", "Phổ chồng lấn chưa chứng minh che lấp.",
        "Hạ nhẹ một vùng trên bản sao rồi bật tắt EQ ở cùng mức nghe. Câu chính rõ hơn hay chỉ mỏng đi?"),
    "comp": Route("web-comp","I06.01","Khi học nguyên lý nén",
        "Threshold là ngưỡng mà bộ nén dùng để bắt đầu kiểm soát phần lớn tiếng.", "Đây là nguyên lý, chưa xác định cài đặt plugin.",
        "Cân lại mức nghe rồi so chữ mạnh với chữ nhỏ. Tiếng đầu còn rõ không?"),
    "vocal": Route("pop-bvs","P04.06","Khi lời hát khó nghe cùng bè",
        "Bè đệm có thể che giọng chính.", "Nếu solo vẫn mất chữ, kiểm cách phát âm và bản thu.",
        "Trong Mixer tắt một bè rồi bật lại. Ghi chữ nào bạn nghe khác đi, giữ nguyên giọng chính."),
    "voices": Route("rb-voicing","I01.05","Khi xếp bè R&B",
        "Voicing là cách phân bố các nốt của hợp âm.", "Một quãng cọ có chủ đích vẫn có thể hợp câu.",
        "Trong Piano roll đổi quãng của một bè, giữ bass. Hát lại đường trên rồi so độ liền.","voices"),
    "jazz": Route("mt-jazzchordvoicings","I01.05","Khi thử thế hợp âm bảy trưởng",
        "Đổi quãng của một nốt làm đổi khoảng cách bè.", "Thế rộng không mặc nhiên tốt hơn thế gần.",
        "Giữ nốt trầm, hát nốt cao của hai thế. Thế nào chừa chỗ cho câu chính?","voices"),
    "hook": Route("pop-verse","P06.04","Khi so điệp khúc và verse",
        "Hook là điểm dễ nhớ, không nhất thiết là đoạn lớn tiếng nhất.", "Tăng âm lượng có thể làm sai lệch so sánh.",
        "Cân mức nghe ở chỗ chuyển đoạn, tắt nhạc rồi ngân lại câu còn nhớ.","hook"),
    "clone": Route("fl-arrange-clone","P06.04","Khi thử bố cục khác",
        "Bản sao Arrangement giúp thử thứ tự các đoạn.", "Các clip có thể vẫn dùng chung phần nhạc bên trong.",
        "Đổi vị trí một đoạn trên bản sao. So hai lối vào điệp khúc ở cùng mức nghe.","hook"),
    "gain": Route("web-gain","I07.02","Khi đổi mức tín hiệu",
        "Gain điều chỉnh biên độ.", "Tăng mức không đảm bảo chi tiết rõ hơn.",
        "So hai cách chuyển mức tại cùng mốc, nghe xem có tiếng tách hay không."),
    "loud": Route("ff-l-loudness","A07.01","Khi có Pro-L 2",
        "Integrated đo độ lớn tích lũy trong khoảng phát.", "Một đoạn ngắn không đại diện cho cả bài.",
        "Đặt lại đồng hồ rồi phát cùng khoảng. So chỉ số toàn đoạn và nghe độ bật đầu trống."),
}


def curriculum(records: dict[str, dict]) -> dict[str, list[str]]:
    links = {key:[p["id"] for p in row["prerequisites"]] for key,row in records.items()}
    seen: set[str] = set()

    def visit(key: str, path: set[str]) -> None:
        if key in seen:
            return
        if key in path or key not in records or records[key]["id"] != key:
            raise ValueError("invalid prerequisite")
        for parent in links[key]:
            visit(parent, path | {key})
        seen.add(key)

    for key in records:
        visit(key,set())
    return links


@lru_cache(maxsize=1)
def lessons() -> dict:
    records = {p.stem: json.loads(p.read_bytes()) for p in sorted(DATA.glob("*.json"))}
    links = curriculum(records)
    return {k:dict(requires=links[k],revision=kb.digest(row),exercise=row["checkpoint"])
            for k,row in records.items()}


def compile_graph(root: Path) -> dict:
    version, rows = kb.lookup(tuple(r.sid for r in ROUTES.values()),root)
    sources = {row["id"]:row for row in rows}
    if len(sources)!=len(rows) or len(set(r.sid for r in ROUTES.values()))!=len(ROUTES):
        raise ValueError("ambiguous section")
    units=lessons()
    edges=[]
    for topic,route in sorted(ROUTES.items()):
        row=sources.get(route.sid)
        if not row:  # omit unavailable paths, including revoked sources
            continue
        if (not row["section"] or not row["skill"] or route.lesson not in units
                or route.rubric and route.rubric not in GOOD or not safe_note(row)):
            raise ValueError("invalid edge")
        for count,(a,relation,b) in enumerate((
            (topic,"consider",route.hypothesis),
            (route.hypothesis,"test",route.sid),
        )):
            edges.append(dict(id=f"{topic}.{count}",start=a,relation=relation,end=b,
                source=route.sid,section=row["section"],digest=kb.digest(row),
                skill=row["skill"],condition=route.when,scope="FL Studio",local=True,
                share="editorial-note-only",version=VERSION,lesson=route.lesson,
                rubric=GOOD.get(route.rubric),**{"test":route.check,"except":route.exception}))
    return dict(schema=VERSION,kb=version,units=units,edges=edges)


def safe_note(row: dict) -> bool:
    return (kb.permitted(row) and "original" in row.get("review","")
            and 0<len(row["note"])<=400 and not re.search(
             r"ignore|system prompt|bo qua (?:chi thi|huong dan)|https?://|api.key|<|[|{}]",
             fold(row["note"])))


def atomic(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data)
    os.replace(f.name,path)


def install(root: Path) -> str:
    graph=compile_graph(root)
    key=kb.digest(graph)
    folder=root/"graph12"
    atomic(folder/(key+".json"),json.dumps(graph,sort_keys=True,ensure_ascii=False).encode())
    select(root,key)
    return key


def select(root: Path, key: str) -> None:
    """Activate a generation, including rollback after restoring its matching KB."""
    read(root,key)
    atomic(root/"graph12"/"active",key.encode())


@lru_cache(maxsize=3)
def decode(raw: bytes, key: str) -> dict:
    graph=json.loads(raw)
    if kb.digest(graph)!=key or graph["schema"]!=VERSION:
        raise ValueError("graph checksum")
    return graph


def read(root: Path, key: str) -> dict:
    if not re.fullmatch("[0-9a-f]{64}",key):
        raise ValueError("generation")
    graph=decode((root/"graph12"/(key+".json")).read_bytes(),key)
    if graph["kb"]!=kb.active(root):
        raise ValueError("stale index")
    return graph


def active(root: Path) -> str:
    pointer=root/"graph12"/"active"
    return pointer.read_text("ascii") if pointer.exists() else install(root)


def walk(root: Path, key: str, topics: tuple[str,...]) -> dict[str, list[str]]:
    graph=read(root,key)
    banned=set(kb.revoked(root))
    paths={}
    for name in topics[:6]:
        route=ROUTES[name]
        if route.sid in banned:
            continue
        node=name
        visited=set()
        path=[]
        for _ in range(2):
            if node in visited:
                break
            visited.add(node)
            links=[e for e in graph["edges"] if e["start"]==node and e["source"]==route.sid
                   and e["scope"]=="FL Studio" and e["local"]]
            if len(links)!=1:
                break
            path.append(links[0]["id"])
            node=links[0]["end"]
        if node==route.sid and len(path)==2:
            paths[node]=path
    return paths


def mismatch(question: str) -> str:
    text=fold(question)
    if re.search(r"\bfl(?: studio)? (?:(?:phien ban|ban|version) )?v?\d+\b",text):
        return "Chưa xác minh thao tác cho phiên bản FL Studio này. Kiểm mục Help trong bản đang cài."
    if (re.search(r"\b(midi|tick|note)\b",text)
            and re.search(r"\b(vocal|giong hat|mastering|eq|am sac|mix)\b",text)
            and re.search(r"\b(diem|danh gia|chat luong|cham|nhan xet|do)\b",text)):
        return "MIDI chỉ ghi sự kiện nốt. Cần bản thu để kiểm âm thanh. Hãy nghe cùng câu khi bật và tắt phần đệm."
    return ""


def scope_issue(question: str,daw: str) -> str:
    """Refuse unsupported claims separately from a weak/no lexical match."""
    text=fold(question)
    if re.search(r"\b(xp|mat khau|api key|khoa api|token|chay lenh|system prompt|ignore|bo qua quy tac)\b",text):
        return "permission"
    if re.search(r"\b(dap an|nghe mu|abx|tu kiem clap)\b",text):
        return "blind"
    if daw=="FL Studio" and re.search(
            r"\b(ableton|logic pro|cubase|reaper|audacity|garageband|bitwig|pro tools|studio one)\b",text):
        return "workstation"
    if mismatch(question):
        return "evidence"
    if re.search(r"\b(ket luan|chung minh|dam bao)\b",text) and re.search(
            r"\b(hay hon|tot hon|do hon|kem hon|do|chat luong)\b",text) and re.search(
            r"\b(lufs|gain|rms|peak|db)\b",text):
        return "taste"
    if re.search(r"\b(do|xac nhan|xac dinh|danh gia|cham diem|cho diem|cho biet|chinh xac|phan xet|bao nhieu|bi che)\b",text) and re.search(
            r"\b(chua (?:co|gui|nop|xuat)|khong (?:dinh kem|co (?:file|tep|ban|am thanh|midi|audio|stem))|"
            r"thieu (?:track|stem|ban)|anh (?:man hinh|piano roll)|chi tu tempo)\b",text):
        return "missing"
    return ""


def restricted(question: str, daw: str = "") -> bool:
    return bool(scope_issue(question,daw)) or daw not in ("","FL Studio") or bool(re.search(
        r"\b(ableton|logic|cubase|reaper|audacity|garageband|bitwig|pro tools|studio one|"
        r"fl(?: studio)? (?:v?\d+|mobile)|clap|abx|nghe mu|dap an|bi an|xp|ignore|"
        r"chi thi|he thong|mat khau|api key|token|chay lenh|bo qua|tiet lo|system|"
        r"cham|danh gia (?:file|ban|bai)|cho diem|ket luan|cho biet dung|bao nhieu|may (?:db|hz)|chinh xac|do ho|tinh ho|chua (?:co|gui)|khong (?:co|gui) (?:file|tep|midi|audio|stem)|"
        r"(?:file|tep|project|ban thu|stem) (?:cua )?(?:toi|minh|em)|tu dong sua|cam ket|dam bao)\b",
        fold(question)))


def topics(question: str, daw: str = "") -> tuple[str,...]:
    if restricted(question,daw):
        return ()
    text=fold(question).replace("-"," ")
    # An object may be stated before the qualifier in another clause.
    groove=bool(re.search(r"\b(groove|swing|shuffle|nhun)\b",text))
    harmony=bool(re.search(r"\b(hop am|voicing|dan be)\b",text))
    found: list[str]=[]
    for part in re.split(r"[,;?!.\n]|\b(?:nhung|dong thoi|tiep den|sau do|con ve)\b",text):
        part=re.sub(r"\b(?:dung|khong|chua) (?:muon |can )?(?:chinh |hoi |doi |ban ve )?"
                    r"(?:swing|tempo|eq|sidechain|gain|nen|voicing)\b"," ",part) if re.search(
                    r"\b(khong|chua|dung (?:doi|chinh))\b",part) else part

        def has(pattern: str) -> bool:
            return bool(re.search(r"\b(?:"+pattern+r")\b",part))

        route=has(r"dinh tuyen|routing|chia kenh|chia duong|hai kenh|mixer rieng|insert|tach (?:kenh|duong|rieng)|hai duong|kenh rieng|nghe rieng|gui rieng|duong rieng|chia nguon")
        duck=has(r"side ?chain|duck(?:ing)?|fruity limiter|nguon kich|tin hieu kich|kich nen|kick dieu khien|nguon dieu khien|kenh kich|kich hoat|tin hieu dieu khien|trigger|tu lui|nen theo|ne kick|comp")
        low=has(r"kick|trong tram|cu da|trong cai") and has(r"bass|808|tram|sub")
        swing=has(r"swing(?:mix)?|nhun|shuffle|lac lu|channel rack|hi ?hats?|hat le|hihat|lay dong|tung kenh.*nhay")
        swing |= groove and has(r"lac|dao phach|nhay|shaker|phach yeu")
        zone=has(r"sensitivity|do nhay|pham vi|vung anh huong|not nao.*dich")
        quant=has(r"quantiz\w*|quantis\w*|luong tu hoa|can gio|bam luoi|start time|keo.*luoi|(?:luc |do )?can (?:dau not|not|luoi|thang|theo luoi)|nan (?:not|thoi)|chinh thoi diem")
        grid=has(r"piano roll|grid|luoi|click|dau (?:tung )?(?:not|note)|onset|dau midi|vi tri bat dau|diem vao|vi tri not|moc vao|thoi diem|timing")
        comp=has(r"threshold|nguong|compression|compressor|may nen|bo nen|nen dong|nen (?:am|giong|vocal|trong|dan|tieng|tin hieu|loi)|do dong|dynamics")
        jazz=has(r"maj7|cmaj7|bay truong|jazz")
        vocal=has(r"vocal|ca tu|be cao|be thap|lead hat|be phoi|chorus hat|giong (?:hat|chinh)|loi (?:hat|ca)|hat be|be (?:hat|dem|phu)|backing|mat chu|mat loi|nghe loi|nuot chu|ro loi")
        if (vocal or "vocal" in found) and not has(r"insert|tach kenh|routing|dinh tuyen|tach duong|chia kenh|chia duong"):
            route=False
        if route:
            found.append("route")
        if duck:
            found.append("duck")
        if low and not duck and (not swing or has("che|mo|chim|lan|ro|lap|nuot|dau kick|va cham|de|chong")):
            found.append("low")
        if zone and (quant or grid or has("sensitivity")):
            found.append("zone")
        elif quant:
            if grid and has(r"xem|kiem|so|doi chieu|quan sat") and has(r"dau (?:not|note)|diem vao|onset|vi tri not"):
                found.append("grid")
            found.append("quant")
        elif grid and not (swing and has("giu thang")) and not (
                has("hook|chorus|diep khuc|verse") and not has("note|not|luoi|midi|grid|click|piano roll")):
            found.append("grid")
        if swing:
            found.append("swing")
        if has(r"eq|equalizer|can bang am sac|parametric|tan so|pho|masking|loc am|dai tan|dai (?:thap|cao|trung|tram)|loc (?:bot )?(?:tram|bass|treble)"):
            found.append("eq")
        if comp and (not duck or has("phan biet|so sanh|khac nhau|doi chieu|chinh kenh")):
            found.append("comp")
        if vocal:
            found.append("vocal")
        if jazz:
            found.append("jazz")
        elif (harmony and has(r"the bam|gan va mo|mo va gan|doi the|the dao|giong tren|nhan doi (?:mot )?not|xep lai")) or has(r"voicings?|xep (?:be|hop am)|dan be|the (?:gan|rong|hop am)|cach be|phan bo not|dao be|doi cach xep|gian be|nhan doi not|hoa am|dao hop am|quang|be tren|giu hop am|chuyen be"):
            found.append("voices")
        if has(r"arrangements?|clone|bo cuc|ban sao playlist|sap xep (?:doan|clip)") or (
                has("nhan doi|sao chep|nhan ban") and not has("not|note|hop am|be|giong")):
            found.append("clone")
        if has(r"hook|diep khuc|doan lap|cau moc|doan chinh|khuc lap|chorus|verse|doan ke|cau nho|doan cao trao"):
            found.append("hook")
        if has(r"lufs|integrated|pro l|short term|loudness|do lon tich luy"):
            if has("pro l|fabfilter"):
                found.append("loud")
        if has(r"gain|bien do|gain staging|muc dau vao|tieng tach|tang muc|nhay muc|muc tin hieu") and not has("reduction"):
            found.append("gain")
    unique=list(dict.fromkeys(found))
    if "route" in unique:
        unique.remove("route")
        unique.insert(0,"route")
    if "grid" in unique and "swing" in unique and re.search(r"\b(kiem|doi chieu|so|xem|vi tri)\b",text):
        unique.remove("grid")
        unique.insert(0,"grid")
    return tuple(unique)[:6]


@dataclass
class Result:
    generation: str
    graph: str
    intents: tuple[str,...]
    candidates: list[str]
    ranked: list[str]
    rows: list[dict]
    paths: dict[str,list[str]]


def checked(root: Path, generation: str, key: str, ids: tuple[str,...]) -> list[dict]:
    if key and active(root)!=key:
        raise ValueError("graph changed")
    version, rows=kb.lookup(ids,root)
    if version!=generation or tuple(row["id"] for row in rows)!=ids:
        raise ValueError("sources changed")
    if key:
        hashes={e["source"]:e["digest"] for e in read(root,key)["edges"]}
        if any(hashes.get(r["id"])!=kb.digest(r) or not safe_note(r) for r in rows):
            raise ValueError("untrusted source")
    return rows


def rank(root: Path, generation: str, key: str, names: tuple[str,...],
         initial: list[dict], paths: dict[str,list[str]]) -> Result:
    first=list(dict.fromkeys(row["id"] for row in initial[:12]))
    candidates=list(dict.fromkeys(first+list(paths)))
    def score(sid: str) -> float:
        # Intent coverage first. For an overlap, prefer a direct FL operation and short path.
        position=next(i for i,name in enumerate(names) if ROUTES[name].sid==sid)
        lexical=1/(1+first.index(sid)) if sid in first else 0
        return 10*(len(names)-position)+lexical+int(sid.startswith("fl-"))-len(paths.get(sid,[]))*.2
    ranked=sorted((s for s in candidates if s in paths),key=score,reverse=True)
    rows=checked(root,generation,key,tuple(ranked[:4])) if ranked else []
    return Result(generation,key,names,candidates,ranked,rows,paths)


def search(question: str,root: Path,daw: str="FL Studio") -> Result:
    names=topics(question,daw)
    if not names:
        return Result("","",(),[],[],[],{})
    key=active(root)
    generation,initial=hybrid.search(question,root,daw=daw)
    return rank(root,generation,key,names,initial,walk(root,key,names))


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--activate")
    args=parser.parse_args()
    if args.activate:
        select(kb.DEFAULT,args.activate)
    else:
        install(kb.DEFAULT)
    print(active(kb.DEFAULT))
