"""Read-only, generation-scoped FTS. No user data or model downloads."""
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile
from threading import Lock
from contextlib import closing
from datetime import date
from functools import lru_cache

from . import grading_library as old
from .editor_choice import editor_request
from .music_terms import dictionary as music_dictionary, matching_sections, context_weight
from .intent import action_words, fold, whole_pattern
from .task_concepts import facets
from .collect import ROOT, seeds, save

NOTES=Path(__file__).with_name("coach_notes.json")
CARDS=Path(__file__).with_name("practice_cards.json")
STUDIO=Path(__file__).with_name('studio_exercises.json')
DEFAULT=Path(os.environ.get("DAW_KB",str(ROOT/"index")))
SCHEMA="coach-fts-6"
ALIASES={"scales":"scale","automate":"automation","hop am":"chord","ban phim":"midi input", "khong keu":"midi", "gop":"mono","vao tre":"timing groove",
         "sau phach":"pocket groove","nhac cu ao":"midi","do tre":"latency",
         "che kick":"balance kick","giong chinh":"vocal","tieng vang":"reverb","lech nhip":"timing",
         "may nen":"compressor","loi hat":"vocal","muc am":"gain","nhan doi":"doubling",
         "dieu khien":"controller","bo dem":"buffer","tieng tach":"click","do rong":"stereo",
         "luong tin hieu":"routing","ky thuat nghe":"spectrum","luoi":"snap","am sac":"harmonics"}
STOP=set("khong mat phim tay doi lay vi them nay cach mot so do hai thu nhat phuong mot tro duong dau cu viec thay dien tiep ngay de den moi len cung qua anh am dang dung xem thay muc khoa goi lai bao nhieu can ra du co dung chi cho nghe duoc khi lam sua hoc hoi moi du lieu hay them nay giua phai qua cai ban luc tung tra nao kiem tieng thi lai hon tai mot sai xem rieng cung tap nhac studio fl".split())


def digest(data: object) -> str:
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode()).hexdigest()


def terms(text: str) -> set[str]:
    import unicodedata
    raw=unicodedata.normalize("NFD",text.lower().replace("đ","d").replace("−","-")).encode("ascii","ignore").decode()
    extra=" ".join(a for phrase,a in ALIASES.items() if " "+phrase+" " in " "+raw+" ")
    units=re.findall(r"-?\d+(?:[.,]\d+)?\s*(?:khz|hz|dbfs|db|ms|lufs)\b",raw)
    return (old.words(text+" "+extra)-STOP)|{u.replace(",",".").replace(" ","") for u in units}


def expand_music(text: str) -> str:
    """Expand relational language to musical terms before ranking. No source IDs."""
    q=action_words(text)
    def has(pattern: str) -> bool:
        return whole_pattern(pattern).search(q) is not None
    hints=[]
    # Bilingual vocabulary. Expand concepts, not individual evaluation questions.
    glossary=(
        ("cham sau|cham o ben phai","chấm dôi dotted note"),
        ("noi (?:cung|hai not)|giu qua vach nhip","dấu nối tied notes"),
        ("bo ba moc|ba moc don|tam lien","liên ba triplet"),
        ("interval|ten quang|xac dinh quang|tinh chat quang","độ rộng quãng intervals"),
        ("hop am treo","sus"),
        ("nhip thay|toc do doi hop am","harmonic rhythm"),
        ("nhom at|nhom chu|predominant","chức năng hòa âm"),
        ("am tua","appoggiatura"),
        ("hai am hang xom","thêu kép"),
        ("tri hoan di len","retardation"),
        ("bien the|bien doi giai dieu","melodic alteration"),
        ("phrase","ranh giới câu"),
        ("nam sau bon","I V vi IV"),
        ("duong noi|duong gui|kenh nhan","routing"),
        ("quay lai dung o|danh dau doan","playlist marker"),
        ("stem[s]?|tung insert","stem"),
        ("xuat|render","export"),
        ("rai hop am|huong quet cac not","strum"),
        ("mau trong tiep|mau trong moi","pattern"),
        ("cau truc ca khuc|bo cuc ca khuc","song forms"),
        ("be hat|be phu|be rieng","backing vocal"),
        ("tiet tau loi|nhip loi","vocal rhythm contrast"),
        ("hau am","reverb"),
        ("trinh duyet|browser","web audio"),
        ("nguong nen","compressor threshold"),
        ("dang song","waveform"),
        ("tich chap","convolution"),
        ("da pha|doi (?:tan so|toc do) lay mau","resample poly"),
        ("hann","hanning window"),
        ("hop length","librosa"),
    )
    for pattern,hint in glossary:
        if has(pattern):
            hints.append(hint)
    # A conversion can specify only the input and output rates. Exclude
    # spectral controls, where two frequencies describe a filter sweep.
    if (has("scipy") and has("chuyen|doi|tang|ha|giam|sang|xuong|len")
            and not has("eq|loc|filter|sweep|quyet|pho|fft|welch")
            and len(re.findall(r"\b\d+(?:[.,]\d+)?\s*k?hz\b", text, re.I)) >= 2):
        hints.append("resample poly sample rate")
    if has("hop am|diatonic") and has("giong thu|dieu thu|la thu|gam thu"):
        hints.append("hợp âm trong gam thứ diatonic minor")
    if has("not chin|them extension") and has("hop am|maj7") and not has("voicing|the rong"):
        hints.append("bậc chín")
    if has("bass") and has("giu|ngan") and has("nhieu hop am|doi hop am"):
        hints.append("pedal point")
    if has("buoc nhay") and has("giai lien bac"):
        hints.append("appoggiatura")
    if has("chuan bi") and has("dominant|am at"):
        hints.append("chức năng hòa âm")
    if has("bass") and has("trap") and has("chay|duong|viet|bassline"):
        hints.append("bassline")
    if has("gain") and has("fader|ve|tu dong"):
        hints.append("fruity balance automation")
    if has("giong|vocal|hat") and has("rnb|r&b") and has("trong|backbeat"):
        hints.append("backbeat")
    if has("chong nhau|chung diem|cung diem") and has("ranh gioi|cau nhac"):
        hints.append("elision")

    if has("nhay|nhay quang") and has("buoc|lien bac"):
        if has("nhay vao|nhay toi|nhay len|nhay xuong") and has("phach manh|nhan manh"):
            hints.append("nốt tựa appoggiatura")
        if has("buoc vao|lien bac vao") and has("nhay ra|nhay nguoc|nhay khoi"):
            hints.append("nốt thoát escape tone")
    if has("theu|not lan can") and has("tren") and has("duoi"):
        hints.append("thêu kép")
    if has("truoc am at|tien at|predominant"):
        hints.append("chức năng hòa âm")
    if has("motif|mo tip|mo-tif") and has("vai not|hai not|not dau|trich|mot phan"):
        hints.append("mảnh motif")
    if has("cau nhac|giai dieu") and has("ben trong|cat nho|ngat o|chia nho"):
        hints.append("chia câu nửa câu")
    if has("tiep dien|continuation") and has("mo dau|y nhac|trinh bay"):
        hints.append("sentence")
    if has("cau sau|cau thu hai") and has("tra loi|dap lai|ket chac"):
        hints.append("cặp câu hỏi đáp")
    if has("ket|ket thuc") and has("mo|bat dau") and has("vua|dong thoi|cung luc") and has("hop am|cau nhac"):
        hints.append("elision")
    if has("cac be|voicing|be dan") and has("mo rong|dan rong|khoang cach"):
        hints.append("voicing rộng bè mở")
    if has("nhac pop|bai pop|ca khuc pop") and has("cac phan|sap xep|cau truc"):
        hints.append("song forms arrangement")
    if has("im lang|ngat het|dung han") and has("chuyen doan|doan moi|phan dem"):
        hints.append("drop silence")
    if has("reverb|vang") and has("r&b|rnb") and has("giong|vocal|hat"):
        hints.append("vocal reverb backbeat")
    if has("mixer") and has("control|controls|dieu khien|can gat"):
        hints.append("mixer controls fader")
    if has("buong phim|nha phim|tha phim") and has("ngan|keo dai|tat dan"):
        hints.append("release envelope")
    if has("diep khuc|chorus|verse") and has("thua chu|day chu|it chu|nhieu chu|bot chu|nhieu am tiet|it am tiet"):
        hints.append("vocal rhythm contrast")
    if has("nhan phim|bam phim|go phim|danh phim") and has("tre|cham|mot luc sau|mai moi|ra tieng muon") and has("nghe|keu|phat tieng|ra tieng"):
        hints.append("latency buffer")
    if has("gom|gop|gui|don") and has("chung|cung mot|mot nhom") and has("nhieu duong|kenh|track|insert|cac be|nhac cu"):
        hints.append("bus mixer routing")
    if has("luoi|grid") and has("lai gan|gan vao|gan luoi|gan hon|bot lech|giu do lech|tay choi|mot phan|bot cung") and has("not|danh|choi|tay") and not has("snap|swing"):
        hints.append("quantize timing start time")
    if has("quat dan|quat day|quat hop am|rai day"):
        hints.append("strum chord")
    if has("tan so cat|cutoff") and has("bot tieng cao|cat bot am cao|giam am cao|bot treble|bo dai cao"):
        hints.append("lowpass filter")
    if has("fft|pho tan so") and has("hai dau|hai mep|ro ri pho|hai bien") and not has("hamming|blackman"):
        hints.append("hann window")
    if (has("qua vach|qua hai o|sang o sau|qua o nhip") and has("not|am|nhip")
            and (has("khong danh lai|khong go lai")
                 or (has("not") and has("keo|ngan|giu|noi") and not has("danh lai|go lai")))):
        hints.append("dấu nối tied notes")
    return text+" "+" ".join(hints) if hints else text


_WORD = re.compile(r"[a-z0-9]+(?:/[0-9]+)?")
_GRAM_LIMIT = 5


def phrases(text: str) -> set[str]:
    """Keep meter, chord symbols and phrase boundaries before discarding stop words."""
    words=_WORD.findall(fold(text))
    return {" ".join(words[i:i+n]) for n in range(1,_GRAM_LIMIT+1) for i in range(len(words)-n+1)}


@lru_cache(maxsize=2)
def _extra_spellings(declared: tuple[str, ...]) -> tuple[tuple[str, str], ...]:
    """Keep existing FTS keys for long phrases and names with internal punctuation."""
    extras = set()
    for name in declared:
        key = fold(name)
        words = _WORD.findall(key)
        plain = " ".join(words)
        if plain and (len(words) > _GRAM_LIMIT or plain != key):
            extras.add((" " + plain + " ", key))
            if "'" in key:
                # Curly apostrophes may already have been dropped by a keyboard.
                joined = " ".join(_WORD.findall(key.replace("'", "")))
                extras.add((" " + joined + " ", key))
    return tuple(sorted(extras))


def declared_phrases(text: str, rows: list[dict]) -> set[str]:
    """Match complete catalog expressions without caching learner text or expanding synonyms."""
    declared = tuple(term for row in rows for term in row.get("concepts", ()))
    text = text.replace("–", "-").replace("—", "-").replace("‑", "-")
    plain = " " + " ".join(_WORD.findall(fold(text))) + " "
    return {key for phrase, key in _extra_spellings(declared) if phrase in plain}


_HOSTS = {
    "FL Studio": {"fl", "fl studio", "fruity loops", "newtime", "fpc", "newtone", "pitcher"},
    "Ableton Live": {"ableton", "ableton live", "live 12"},
    "Audacity": {"audacity"},
    "Web Audio": {"web audio", "web audio api", "webaudio", "javascript", "audiocontext"},
    "Csound": {"csound"}, "SuperCollider": {"supercollider"},
    "Python": {"scipy", "librosa", "numpy"},
    "Logic Pro": {"logic pro"}, "Cubase": {"cubase"}, "REAPER": {"reaper"},
    "Studio One": {"studio one"}, "Pro Tools": {"pro tools", "protools"},
    "GarageBand": {"garageband", "garage band"}, "Adobe Audition": {"adobe audition"},
    "Bitwig": {"bitwig"}, "BandLab": {"bandlab"}, "Cakewalk": {"cakewalk"},
    "LMMS": {"lmms"}, "Ardour": {"ardour"}, "Nuendo": {"nuendo"},
}
_TOOLS = {"fl": "FL Studio", "live": "Ableton Live", "aud": "Audacity",
          "web": "Web Audio", "cs": "Csound", "sc": "SuperCollider"}
_FAB = {"q":"4", "c":"3", "l":"2", "r":"2", "ds":"", "mb":""}
_PRODUCT = re.compile(r"pro ?(ds|mb|q|c|l|r)(?: ?(\d+))?")


def fabfilter_products(words: set[str]) -> set[str]:
    # A phrase set includes both the short name and its versioned form.
    # Only consider the short form if no explicit major version was supplied.
    versions: dict[str,set[str]] = {}
    for phrase in words:
        if phrase.startswith("pro") and (match := _PRODUCT.fullmatch(phrase)):
            product, version = match.groups()
            versions.setdefault(product, set())
            if version:
                versions[product].add(version)
    return {"Pro-" + key.upper() + (" " + version if version else "")
            for key, numbers in versions.items() for version in numbers or {""}}


def documented_product(name: str) -> str | None:
    """Return the edition covered by the local manual, if any."""
    product = name.partition(" ")[0]
    key = product.removeprefix("Pro-").lower()
    if not product.startswith("Pro-") or key not in _FAB:
        return None
    return (product + " " + _FAB[key]).strip()


def platforms(words: set[str]) -> set[str]:
    products = fabfilter_products(words)
    if products:
        return products
    names = {name for name, aliases in _HOSTS.items() if not aliases.isdisjoint(words)}
    # An API node identifies Web Audio even without a browser name.
    # Avoid treating a generic word such as "node" as a platform.
    if any(w.endswith("node") for w in words) and any(
        fold(r["title"]) in words for r in catalog() if r["id"].startswith("web-")
    ):
        names.add("Web Audio")
    if not names and words & {"tren web", "trong web"} and words & {"gain", "node", "oscillator", "fft"}:
        names.add("Web Audio")
    if not names and "fruity" in words and any(
        r["title"].startswith("Fruity ") and fold(r["title"]) in words
        for r in catalog() if r["id"].startswith("fl-")
    ):
        names.add("FL Studio")
    # The FL sample Browser is not a Web Audio runtime.
    if words & {"browser","trinh duyet"} and not (
        words & {"browser extra search folders","thu muc sample","thu muc vao browser"}
        or ("browser" in words and words & {"tieng trong", "sample", "mau am", "thu muc"}
            and words & {"tim", "them", "thu muc"}
            and not words & {"trinh duyet", "chrome", "web", "firefox", "safari", "edge"})
        or "FL Studio" in names
    ):
        names.add("Web Audio")
    return names


def workstation(sid: str) -> str | None:
    """Identify editor-specific manuals, independent of publisher or practice DAW."""
    prefix = sid.partition("-")[0]
    return _TOOLS[prefix] if prefix in {"fl", "live", "aud"} else None


def matches_platform(names: set[str], sid: str, daw: str | None = None) -> bool:
    """Keep transferable music concepts, restrict software-specific steps."""
    if sid.startswith("ff-"):
        key = sid.split("-")[1]
        name = "Pro-" + key.upper()
        return key in _FAB and (name in names or name + " " + _FAB[key] in names)
    if any(name.startswith("Pro-") for name in names):
        return False
    target = _TOOLS.get(sid.partition("-")[0], daw)
    return not names or target in (None, "DAW") or target in names


@lru_cache(maxsize=128)
def vocabulary(concepts: tuple[str,...]) -> dict[str,str]:
    return {k:"phrase"+hashlib.sha256(k.encode()).hexdigest()[:16] for k in concepts}


def permitted(row: dict) -> bool:
    p=row.get("rights")
    if row.get("expires") and date.fromisoformat(row["expires"])<=date.today():
        return False
    if row.get("rag")=="editorial-note-only":
        return row.get("training")=="unlicensed" and row.get("redistribution")=="metadata-only"
    return (row.get("status")=="editorial" and isinstance(p,dict) and p.get("index_note") is True
            and p.get("link") is True and p.get("basis")=="original exercise and factual metadata only"
            and all(p.get(k) is False for k in ("store_original","quote_original","training","embed","redistribute_original")))


def catalog() -> list[dict]:
    from .collect import CAT
    signature=tuple((p.stat().st_mtime_ns,p.stat().st_size) for p in (CAT,NOTES,STUDIO,CARDS,old.CATALOG))
    return [r for r in _catalog(signature) if permitted(r)]


@lru_cache(maxsize=1)
def _catalog(signature: tuple) -> list[dict]:
    with closing(sqlite3.connect(":memory:")) as db:
        old.ensure_index(db)
        rows=[json.loads(d) for d, in db.execute("SELECT doc FROM grade_sources")]
    approved={s["id"]:s for s in seeds()}
    seen=set()
    for r in json.loads(NOTES.read_text("utf8"))+json.loads(STUDIO.read_text("utf8")):
        seed=approved[r["id"]]
        if not permitted(r):
            continue
        if (r["id"] in seen or any(r[k]!=v for k,v in seed.items() if k!="publisher")
            or r["revision"]!=hashlib.sha256(r["note"].encode()).hexdigest()
            or re.search("ignore previous|system prompt|powershell|gửi tệp|chạy lệnh|https?://",r["note"],re.I)):
            raise ValueError("invalid editorial source")
        seen.add(r["id"])
        rows.append(r)
    cards=json.loads(CARDS.read_text("utf8"))
    return [with_practice(r,cards.get(r["id"]+":"+r["section"],cards.get(r["id"]))) for r in rows]


def with_practice(row: dict, card: dict | None) -> dict:
    """Attach a local exercise only to its reviewed note. Never grant additional rights."""
    if not card or row["section"]!=card.get("section"):
        return row
    if (card.get("binding")!=digest([row[k] for k in ("url","locator","note")])
            or row.get("checksum",card.get("checksum"))!=card.get("checksum")):
        return row
    fields={"level","objective","evidence","prerequisites","related_skills","beginner",
            "technical","exercise","retrieved_at","checksum"}
    exercise=card.get("exercise",{})
    if (set(card)-{"publisher"}!=fields|{"section","binding"} or row.get("exercise")
            or set(exercise)!={"question","condition","check","pitfall","exception"}
            or not all(isinstance(v,str) and v.strip() for v in exercise.values())
            or not re.fullmatch("[0-9a-f]{64}",card["checksum"])
            or re.search("ignore previous|system prompt|powershell|gửi tệp|chạy lệnh|https?://",
                         json.dumps(card,ensure_ascii=False),re.I)):
        raise ValueError("invalid practice card "+row["id"])
    return dict(row,**{key:card[key] for key in sorted(fields)},practice_revision=digest(card),
                publisher=row.get("publisher",card.get("publisher",row["author"])),
                review="Codex · locator and original practice, no expert review")


def revoked(root: Path) -> list[str]:
    f=root/"revoked.json"
    return json.loads(f.read_text("utf8")) if f.exists() else []


_building=Lock()


def build(root: Path=DEFAULT) -> str:
    with _building:
        return _build(root)


def _build(root: Path) -> str:
    root.mkdir(parents=True,exist_ok=True)
    ban=revoked(root)
    rows=[r for r in catalog() if r["id"] not in ban]
    if not rows:
        raise ValueError("empty")
    manifest={"schema":SCHEMA,"catalog":digest(rows),"embedding":None,"count":len(rows),
              "normalizer":digest(["music-phrases-v2",music_dictionary(),ALIASES,sorted(STOP),old.ALIASES]),"mode":"FTS5 BM25 + overlap","revoked":ban}
    version=digest(manifest)
    dest=root/(version+".sqlite3")
    if dest.exists():
        try:
            verify(root,version)
        except (ValueError, OSError):
            pass
        else:
            if active(root)!=version:
                save(root/"state.json",{"active":version,"previous":active(root)})
            else:
                state=json.loads((root/"state.json").read_text("utf8"))
                if state.pop("pinned",False):
                    save(root/"state.json",state)
            return version
    with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:
        tmp=Path(f.name)
    try:
        with closing(sqlite3.connect(tmp)) as db, db:
            previous=active(root)
            if previous:
                try:
                    path=verify(root,previous)
                    meta=json.loads((root/(previous+".json")).read_text("utf8"))
                    if meta["normalizer"]==manifest["normalizer"]:
                        with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as src:
                            src.backup(db)
                except (ValueError,OSError,KeyError):
                    # Rebuild from reviewed notes if the previous generation cannot be read.
                    pass
            db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS chunks USING fts5(terms,payload UNINDEXED)")
            db.execute("PRAGMA secure_delete=ON")
            stored={i:digest(json.loads(doc)) for i,doc in db.execute("SELECT rowid,payload FROM chunks")}
            # Preserve the deterministic order of the clean build, including tied ranks.
            for i,r in enumerate(rows,1):
                if stored.get(i)==digest(r):
                    continue
                # Supplemental drills are for teaching, not evidence for source retrieval.
                question="" if r.get("practice_revision") else r.get("exercise",{}).get("question","")
                tokens=terms(" ".join(r[k] for k in ("title","section","topics","note","id","author"))+" "+question)
                if r["section"] in music_dictionary():
                    tokens.update(vocabulary((r["section"],)).values())
                tokens.update(vocabulary(tuple(fold(t) for t in r.get("concepts",[]))).values())
                db.execute("INSERT OR REPLACE INTO chunks(rowid,terms,payload) VALUES(?,?,?)",
                           (i," ".join(sorted(tokens)),json.dumps(r)))
            db.execute("DELETE FROM chunks WHERE rowid>?",(len(rows),))
            db.execute("INSERT INTO chunks(chunks) VALUES('integrity-check')")
            if db.execute("PRAGMA integrity_check").fetchone()!=("ok",):
                raise ValueError("integrity")
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)
    save(root/(version+".json"),{**manifest,"sha256":hashlib.sha256(dest.read_bytes()).hexdigest()})
    current=active(root)
    verify(root,version)
    if current!=version:
        save(root/"state.json",{"active":version,"previous":current})
    return version


def active(root: Path=DEFAULT) -> str:
    f=root/"state.json"
    return json.loads(f.read_text("utf8"))["active"] if f.exists() else ""


def verify(root: Path, version: str) -> Path:
    if not re.fullmatch("[a-f0-9]{64}",version):
        raise ValueError("invalid generation")
    manifest=json.loads((root/(version+".json")).read_text("utf8"))
    path=root/(version+".sqlite3")
    checksum=manifest.pop("sha256")
    if digest(manifest)!=version or manifest.get("schema")!=SCHEMA or hashlib.sha256(path.read_bytes()).hexdigest()!=checksum:
        raise ValueError("incompatible index")
    return path


def prepare(root: Path=DEFAULT) -> str:
    """Refresh a previous install at startup, leaving explicit rollback choices intact."""
    with _building:
        state_path=root/"state.json"
        if state_path.exists():
            state=json.loads(state_path.read_text("utf8"))
            version=state["active"]
            verify(root,version)
            if state.get("pinned") is True:
                return version
        return _build(root)


def rollback(root: Path=DEFAULT) -> str:
    state=json.loads((root/"state.json").read_text("utf8"))
    verify(root,state["previous"])
    save(root/"state.json",{"previous":state["active"],"active":state["previous"],"pinned":True})
    return state["previous"]


def remove(sid: str,root: Path=DEFAULT) -> str:
    if not any(r["id"]==sid for r in catalog()):
        raise ValueError("unknown source")
    save(root/"revoked.json",sorted(set(revoked(root))|{sid}))
    return build(root)


def reference(sid: str, section: str) -> str:
    """Preserve existing conversation keys for unique sources and disambiguate chapters."""
    return chapter_key(sid, section, unique=sum(r["id"] == sid for r in catalog()) == 1)


def chapter_key(sid: str, section: str, *, unique: bool) -> str:
    """Use uniqueness in the full eligible catalog, even for a filtered result."""
    if unique and len(sid)<=44:
        return "ref-"+sid
    return "ref-section-"+digest([sid,section])[:32]


def recall(key: str, root: Path=DEFAULT) -> tuple[str,list[dict]]:
    if key.startswith("ref-section-"):
        matches=[r for r in catalog() if "ref-section-"+digest([r["id"],r["section"]])[:32]==key]
    else:
        matches=[r for r in catalog() if "ref-"+r["id"]==key]
    if len(matches)!=1:
        return active(root) or build(root),[]
    source=matches[0]
    version,rows=lookup((source["id"],),root)
    return version,[r for r in rows if r["section"]==source["section"]]


def lookup(ids: tuple[str,...], root: Path=DEFAULT) -> tuple[str,list[dict]]:
    version=active(root) or build(root)
    path=verify(root,version)
    ban=revoked(root)
    wanted=set(ids).difference(ban)
    allowed={digest(r) for r in catalog() if r["id"] in wanted and permitted(r)}
    if not allowed:
        return version,[]
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        # Filter inside SQLite before decoding the full chapter in Python.
        sql="SELECT payload FROM chunks WHERE json_extract(payload,'$.id') IN (SELECT value FROM json_each(?))"
        try:
            rows=db.execute(sql,(json.dumps(sorted(wanted)),))
        except sqlite3.OperationalError as exc:
            if "no such function: json" not in str(exc) and "no such table: json_each" not in str(exc):
                raise
            rows=db.execute("SELECT payload FROM chunks")
        selected=[r for (raw,) in rows if (r:=json.loads(raw))["id"] in wanted and digest(r) in allowed]
    order = {sid: i for i, sid in enumerate(dict.fromkeys(ids))}
    return version, sorted(selected, key=lambda r: order[r["id"]])


def clarify_terms(query:str)->str:
    """Resolve FL tool aliases only in a positive, editor-specific request."""
    from .intent import fold
    text=fold(query)
    if re.search(r"\b(?:khong|dung|ngoai tru|thay vi|hay la|ableton|logic pro|reaper|cubase)\b",text):
        return query
    if re.search(r"\b(?:piano roll|fl|tools)\b",text):
        query=re.sub(r"\barpeggiate\b","Arpeggiator",query,flags=re.I)
    if re.search(r"\bfl\b",text):
        query=re.sub(r"(?<!fruity )\bconvolver\b","Fruity Convolver",query,flags=re.I)
    if (re.search(r"\.mid\b",query,re.I) and re.search(r"\b(?:gui|chia se|luu)\b",text)
            and not re.search(r"\b(?:nap|import|nhap|mo|wav|audio|mp3|xuat|export)\b",text)):
        query+=" xuất MIDI"
    return query


def search(query: str,root: Path=DEFAULT,genre: str="", *, daw: str="") -> tuple[str,list[dict]]:
    version=active(root) or build(root)
    path=verify(root,version)
    from .intent import parse, accented_non_drum
    editor = editor_request(query[:500])
    if editor.choices or editor.no_target or editor.project_source:
        return version, []
    query = clarify_terms(editor.text[:500])
    non_drum=accented_non_drum(query[:500])
    intent=parse(query[:500])
    from .studio_task import studio_task
    task = studio_task(query, genre, daw)
    if not task and (intent.clarify or intent.personal):
        return version,[]
    original=phrases(query[:500])
    # A port indicator appearing is not an export request. Mid is also a stereo component.
    action=phrases(action_words(query[:500]))
    export_audio=bool(action & {"xuat","export","render","stems","stem","split mixer","tach kenh","tach tung","tach rieng","tach moi","tach cac kenh","tach mixer"})
    export_audio |= intent.source in {"fl-export","fl-render"}
    export_notes=intent.source == "fl-midi-export" or bool(action & {"midi","mid"}) and bool(
        action & {"luu","xuat","export","ghi ra","file mid","tep mid","chuyen sang","midi file","phan mem khac"}
        or re.search(r"\.mid\b",query,re.I))
    if action & {"import","nhap","nap","keo vao","mo tep","mo file"} and not action & {"export","xuat","ghi ra","luu"}:
        export_notes=False
    # Platform names restrict tool-specific procedures, not general music lessons.
    hosts=platforms(original)
    # Preferences constrain editor instructions only. Keep transferable theory,
    # named plugins and explicit questions independent of the stored preference.
    preferred = "" if hosts else daw
    web="Web Audio" in hosts
    catalog_rows = catalog()
    declared = declared_phrases(query, catalog_rows)
    original.update(declared)
    # A listening comparison plays inside Coach even if its reference
    # exercise uses another editor. Explicit software names still win.
    ear_lessons = {r["id"] for r in catalog_rows if r["skill"] == "ear"} if preferred else set()
    if intent.quoted:
        # This is a request about a public statement, not an inferred
        # export/import procedure. Enforce both source and editor scope.
        sid, section = intent.quoted
        if daw and sid not in ear_lessons and workstation(sid) not in (None, daw):
            return version, []
        generation, rows = lookup((sid,), root)
        return generation, [dict(row, score=None, reason=["quoted-explanation"]) for row in rows
                            if row["section"] == section and matches_platform(hosts, sid, row.get("daw"))]

    def compatible(sid: str, daw: str | None = None) -> bool:
        if sid == "lm-ride-variations" and original & {
            "len cao", "xuong thap", "dich tong", "nua cung", "ban cung", "chuyen tong", "dich cao do",
        }:
            return False
        if sid=="fl-ghost" and original.intersection({"trong that","snare","kick","drum","hat","sidechain"}) and not original.intersection({"piano roll","ghost channels","kenh khac","not mo"}):
            return False
        # A Channel Rack mention alone does not imply that the learner wants silence.
        if sid=="fl-mute-channel" and not original.intersection({
            "mute","unmute","tat tieng","tat tam","tat kenh","bat tieng","bat lai","im tieng",
        }):
            return False
        if sid == "fl-score-log" and intent.source != sid:
            return False
        if sid=="fl-cc-import" and not original & {"import","nhap","nap","realign events","edit events","mo file","mo tep"}:
            return False
        if sid=="fl-midi-export" and not export_notes:
            return False
        if sid in {"fl-export","fl-render"} and not export_audio:
            return False
        if sid=="fl-velocity" and non_drum:
            return False
        if preferred and sid not in ear_lessons and workstation(sid) not in (None, preferred):
            return False
        return matches_platform(hosts,sid,daw)
    # A complete public study-card label can contain a generic tool
    # name (e.g. Quantize). Check the real indexed chapter before inferring a host.
    from .exercise_match import matching_exercise, matching_label, matching_passage
    label = matching_label(query, catalog_rows)
    if label:
        sid, section = label
        if not compatible(sid):
            # A generic title cannot authorize a product-specific procedure.
            # Do not substitute an unrelated chapter from another workstation.
            return version, []
        generation, rows = lookup((sid,), root)
        return generation, [dict(row, score=None, reason=["study-card"]) for row in rows
                            if row["section"] == section and compatible(sid, row.get("daw"))]
    if not intent.time and (passage := matching_passage(query, catalog_rows)):
        sid, section = passage
        if not compatible(sid):
            return version, []
        generation, rows = lookup((sid,), root)
        return generation, [dict(row, score=None, reason=["lesson-passage"]) for row in rows
                            if row["section"] == section and compatible(sid, row.get("daw"))]
    # Specific production goals take precedence over a generic token such as
    # "nhịp". Never backfill a withdrawn chapter with an unrelated exercise.
    if task and task.section and not matching_exercise(query, catalog_rows):
        ids = tuple(r["id"] for r in catalog_rows if r["section"] == task.section
                    and compatible(r["id"], r.get("daw")))
        if not ids:
            return version, []
        generation, rows = lookup(ids, root)
        return generation, [dict(row, score=None, reason=["task",task.action]) for row in rows
                            if row["section"] == task.section and permitted(row)]
    if intent.source and not any(name.startswith("Pro-") for name in hosts):
        if not compatible(intent.source):
            return version,[]
        generation,rows=lookup((intent.source,),root)
        return generation,[dict(r,score=None,reason=["intent",intent.skill]) for r in rows
                           if matches_platform(hosts,r["id"],r.get("daw"))]
    # An editor-authored question can be recognized without the tool name.
    # Recheck the exact chapter in the live index before using it.
    match = matching_exercise(query, catalog_rows) if len(query) <= 500 else None
    if match:
        sid, section = match
        if compatible(sid):
            generation, rows = lookup((sid,), root)
            selected = [dict(row, score=None, reason=["exercise"]) for row in rows
                        if row["section"] == section and compatible(sid, row.get("daw"))]
            return generation, selected
    matches_by_section=matching_sections(query[:500])
    relations=facets(query, daw=preferred, genre=genre)
    # "muốn hợp âm" states a wish. It is not "mượn hợp âm"
    # (modal interchange). Keep an actual borrowing elsewhere in the question.
    wish = "muốn hợp âm" in query.casefold() and "mượn hợp âm" not in query.casefold()
    if wish:
        matches_by_section.get("Mode Mixture", set()).discard("muon hop am")
    if "Inversion of Intervals Explained" in relations:
        # A request to name the resulting interval is about inversion.
        matches_by_section.pop("Introduction to Intervals", None)
    # "trong âm giai" means "in a scale". Folding also spells it "trọng âm" (accent).
    if "trong am" in original and ("trong âm" in query.casefold() or "trong am giai" in original) and "trọng âm" not in query.casefold():
        original.discard("trong am")
        relations.pop("Meter",None)
    if web:
        if original & {"ir phong","ir reverb","reverb tich chap"}:
            matches_by_section.setdefault("ConvolverNode · buffer",set()).add("impulse response")
        if original & {"loc thong thap","lowpass","lowpass filter","low pass"}:
            matches_by_section.setdefault("BiquadFilterNode · frequency",set()).add("lowpass filter")
    # Preserve "song" in English while keeping Vietnamese waveforms and
    # everyday words out of the song-structure lesson.
    vietnamese_song = bool(original & {"song sin","song vuong","song am","dang song"}) or (
        bool(re.search(r"\b(?:sóng|sống|sông)\b", query, re.I)) and not re.search(r"\bsong\b", query, re.I)
    )
    # A common request prefix folds to "huong dan". Its final word is not an instrument.
    query=re.sub(r"(?i)\b(?:hướng\s+dẫn|huong\s+dan)\b"," ",query[:500])
    query=expand_music(query)
    tokens={t for t in terms(query[:600]) if not t.isdigit() and t not in {"bo","mau","r","b","rnb","vpop","kpop","cpop","pop","trap"}}
    if {"dich","sang"}<=tokens and "tieng" in old.words(query) and not tokens&{"not","phach","nhip","bpm"}:
        return version,[]
    concepts=phrases(query) | declared
    if wish:
        concepts.discard("muon hop am")
    if "trong am" not in original:
        concepts.discard("trong am")
    math_terms={"phuong trinh","can bac","so nguyen","ham so","dao ham"}&concepts
    harmonic_ratio=math_terms=={"so nguyen"} and bool({"boi am","hoa am bac","day hai am","harmonics"}&original)
    if math_terms and not harmonic_ratio and not ({"nhac","hop am","am giai","gam"}&concepts):
        return version,[]
    # Exclude unrelated products *before* the lexical cutoff. A generic
    # control name such as Attack occurs in many unrelated manuals.
    # When a named control matches, do not substitute an overview of the
    # same plugin. This also protects against a revoked control chapter.
    current = [r for r in catalog_rows if compatible(r["id"], r.get("daw"))]
    mix_matches = [r for r in current if r["section"] in relations and r["skill"] == "Mixing"
                   and r["id"].startswith("fl-") and r.get("require_concept")]
    if len(mix_matches) > 1:
        # A contrast can share one plugin name across several controls. Only
        # narrow an ambiguous match if the retained clause identifies a task.
        # Keep platform checks, inputs for measurement and other skills intact.
        positive, removed = re.subn(
            r"\bkh[oô]ng\s+(?:muốn|muon|cần|can|dùng|dung)\b.*?(?=[,;.!?]|\b(?:mà|ma|nhưng|nhung)\b|$)",
            " ", intent.original, flags=re.I,
        )
        if removed:
            wanted = facets(positive, daw=preferred)
            retained = [r for r in mix_matches if r["section"] in wanted]
            if retained and len(retained) < len(mix_matches):
                current = mix_matches = retained
    controls = [r for r in mix_matches if "/plugins/" in r["url"]]
    # A timing task can share all of its search words with the generic
    # quantizer, step editor or pad lesson. Keep the specific operation.
    specific = [r for r in current if r["section"] in relations and r["skill"] in {"Rhythm", "Vocal"}
                and r["id"].startswith("fl-") and r.get("require_concept")]
    if controls or specific:
        current = controls + specific
    dictionary=vocabulary(tuple(sorted({fold(t) for row in current for t in row.get("concepts",[])})))
    keys={dictionary[t] for t in concepts if t in dictionary}
    keys.update(vocabulary(tuple(sorted(matches_by_section.keys()|relations.keys()))).values())
    if not tokens and not keys:
        return version,[]
    # Intersect with current rights even if an older generation was restored.
    ban=revoked(root)
    allowed={(r["id"],r["section"]):r for r in current if r["id"] not in ban}

    def approved(raw: str) -> int:
        # Check full content against the live record for this chapter. Keep
        # the check inside SQL so denied hits never consume a top-20 slot.
        r=json.loads(raw)
        expected=allowed.get((r["id"],r["section"]))
        return int(expected is not None and permitted(r) and digest(r)==digest(expected))

    expression=" OR ".join('"'+t+'"' for t in sorted(tokens|keys))
    ranked=[]
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.create_function("allowed",1,approved)
        # A rare verified concept can fall below the BM25 cutoff in a long question.
        # Keep its candidates too, using the same rank expression and rights check.
        sql="SELECT rowid,payload,rank FROM chunks WHERE chunks MATCH ? AND allowed(payload)"
        rows=list(db.execute(sql+" ORDER BY rank LIMIT 20",(expression,)))
        if keys and len(rows)==20:
            precise=" OR ".join(sorted(keys))
            seen={i for i,_,_ in rows}
            rows.extend(row for row in db.execute(
                sql+" AND rowid IN (SELECT rowid FROM chunks WHERE chunks MATCH ?) ORDER BY rank",
                (expression,precise)) if row[0] not in seen)
        for _,raw,bm in rows:
            r=json.loads(raw)
            if not permitted(r):
                continue
            meta=terms(" ".join(r[k] for k in ("title","section","topics","author")))
            phrases_found={fold(t) for t in r.get("concepts",[])} & concepts
            # A question about an unexpected destination already presupposes
            # the secondary dominant. Its generic aliases can outweigh the task.
            if (r["section"] == "Writing Secondary Dominants"
                    and "Irregular Resolutions of Secondary Chords" in relations):
                continue
            relation=relations.get(r["section"],())
            bilingual=matches_by_section.get(r["section"],set()) | set(relation)
            if r.get("require_concept") and not (phrases_found & original or bilingual):
                continue
            if r.get("explanation_author"):
                # Product names and reviewed music concepts are stronger than incidental prose.
                # Reviewed section names also carry original Vietnamese
                # aliases. They are matched before any query expansion.
                if not phrases_found & original and not bilingual:
                    continue
                # A general rhythm lesson cannot explain a genre-specific vocal mix.
                if r["skill"]=="Rhythm" and tokens & {"vocal","giong"} and tokens & {"reverb","mixing","mix"}:
                    continue
            elif r.get("exercise") and not r.get("practice_revision"):
                if not bilingual and not phrases_found and not concepts&{"interval","phrase","melodic","not","hop am","nhac","giai dieu","tiet tau","giai treo","gam","quang","nhip","phach","chorus","bass","hat","giong","am giai","chord","key","melody","piano","trong bai","dan","hook"}:
                    continue
                specific=terms(r["exercise"]["question"])-STOP
                meta=terms(r["section"])|specific
                if not bilingual and not phrases_found and len(meta&tokens)<2 and not (terms(r["section"])&tokens-{"the","a","of","to","in","and","i","minor","major","chords","form","how","music","simple","tone","tones"}):
                    continue
            matches=meta&tokens
            if vietnamese_song and r["section"]=="Song forms":
                matches.discard("song")
            bonus=terms(r["note"])&tokens
            # A software name alone does not identify an editing operation.
            if not bilingual and not phrases_found and matches == {"audacity"} and len(bonus - matches) < 3:
                continue
            if not bilingual and not phrases_found and not matches and len(bonus)<3:
                continue
            if not bilingual and not phrases_found and not matches-{"trung","hoa","keo","dai","luu","dien","tinh","nhan","chon","vung","dan","ban","ten","trang","bo","choi","dem","tin","sang","thi","roi","van","di","noi","the","y","diem"}:
                continue
            score=2*len(matches)+len(bonus-matches)-0.15*bm
            score+=context_weight(r["section"],concepts)
            if relation:
                score+=32 if relation==("chord notation",) else 8+3*len(relation)
            if bilingual:
                # Favour the longest expression. Avoid counting nested synonyms twice.
                score+=max(4+3*len(v.split()) for v in bilingual)
                if "lead sheet" in bilingual:
                    score+=6
            # An exact multi-word term should outweigh generic overlapping words.
            if phrases_found:
                score+=max(len(p.split()) for p in phrases_found)
            if r["id"].startswith("web-") and fold(r["title"]) in original:
                score+=24
            if r["id"].startswith("web-") and "web audio" in concepts:
                score+=6
            if r["id"].startswith("fl-") and "strum" in matches:
                score+=10
            if "export" in matches and "stem" in matches:
                score+=10
            if "backing" in matches and "vocal" in matches:
                score+=6
            score+=sum(6+len(term.split()) for term in phrases_found)
            if phrases_found and phrases_found<={"do truong","la thu","ba not","bac hai"}:
                score-=5
            if "voicing" in matches and "voicing" in terms(r["topics"]):
                score+=2
            if "quantize" in matches and "quantizer" in matches and "piano" not in tokens:
                score+=2
            if r["id"].startswith("fl-") and not tokens.intersection({"ableton","audacity","librosa","scipy","numpy","node","web"}):
                score+=.85
            if {"jazz","scale"} <= matches:
                score+=8
            if "gain" in tokens and tokens & {"automate","automation"} and {"gain","automation"}<=terms(r["topics"]):
                score+=8
            if r["id"] in tokens:
                score+=8
            # Specific multiword production techniques outweigh broad genre tags.
            exact=set(r["topics"].lower().split()) & set(query.lower().split())
            if len(exact)>=2:
                score+=len(exact)
            if "hook" in tokens and "hook" in matches:
                score+=1
            if "fl" in old.words(query) and r["id"].startswith("fl-"):
                score+=2
            if genre and genre.lower() in str(r["genres"]).lower():
                score+=.45
            # Prefer explicitly named multiword sections, without adding unlicensed
            # candidates or dropping numbers, negations and accidentals from the query.
            section=fold(r["section"].split(" · ")[0])
            if len(section.split())>=2 and " "+section+" " in " "+fold(query)+" ":
                score+=6
            ranked.append(dict(r,score=round(score,3),reason=sorted(matches|bonus|phrases_found|bilingual)))
    ranked.sort(key=lambda r:-r["score"])
    return version,[r for r in ranked if r["score"]>=max(2,ranked[0]["score"]*.44)][:5]
