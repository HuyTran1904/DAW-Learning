"""Resolve concrete FL tools before general musical topics.

Names nominate chapters only. The canonical, current editorial row supplies
the action, conditions and listening check. Never read worksheets here.
"""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import re
from . import knowledge as kb
from .intent import fold
from .tasks13 import GHOST

# Short FL terminology pairs. Require the device as well as the parameter
# where the same operation exists in several different editors.
DEVICES={
    "newtone":{
        "newtone":"pitch variation|bien thien|dao dong|duong (?:di )?cao do|cao do (?:trong|ben trong)|ramp in|ramp out",
        "tune-note":"fine tune|cent|nua cung|vi chinh|cao do mot",
        "tune-join":"transition|luot|luyen|noi.*(?:not|chu)",
        "tune-vowel":"formant|cong huong|mau nguyen am",
        "tune-slice":"tach|cat khoi|cut mode","tune-edge":"mep|duoi chu|rut thoi gian",
        "tune-score":"send|sang midi|sang nhac cu|thanh not|piano roll"},
    "pitcher":{
        "tune-pass":"bypass|bo sua|di tu nhien|giu nguyen.*not",
        "tune-ref":"tham chieu|ref|kenh trai|kenh phai",
        "tune-floor":"min|day dai|thap nhat|tieng tram|tan so thap",
        "tune-harmony":"midi|harmonize|tao be|dieu khien be",
        "tune-scale":"scale|gam|tap not|not.*(?:sai|loai|cho phep)"},
    "newtime":{
        "audio-downbeat":"downbeat|phach (?:dau|mot)|dau o",
        "audio-warp":"co gian|warp|keo mot|doi mot diem",
        "audio-groove":"groove|nhun","audio-shift":"shift|nhom moc"},
    "reeverb|reverb":{
        "room-low":"l.cut|duc|u|low cut","room-delay":"delay|tre dau|phu am|bat dau vang",
        "room-width":"sep|rong|thu hep"},
    "delay 3":{
        "ping":"ping pong|luan phien|hai tai","echo-filter":"cutoff|toi|loc|low pass"},
    "fpc":{"pad-cycle":"round robin|cycle|luan phien|ngau nhien","pad-dynamics":"layer|manh.*nhe|nhe.*manh"},
    "quantizer":{"quant-zone":"sensitivity|vung|pham vi","quant-tail":"duoi|ket thuc"},
}
NAMES={
    "import":"(?:nhap|import) (?:tep |file |track |not )?(?:midi|mid)",
    "step-burn":"burn (?:selected channels|to pattern)|(?:lap|loop).*buoc that",
    "vocode":"(?:fruity )?vocoder",
    "formula":"formula controller|dieu khien bang cong thuc","surface":"control surface",
    "stamp":r"chord stamp|dong hop am|piano roll.*\bstamp|stamp.*(?:piano roll|hop am)","articulate":"articulator|articulate",
    "chopper":"chopper|(?:cat|xat|chia).*not dai.*(?:nhat|doan|not ngan)",
    "flam":"flam","pr-lfo":"lfo.*event editor|event editor.*lfo",
    "flip":r"dao (?:nguoc )?thu tu.*(?:not|cau)|flip horizontal|flip.*piano roll|piano roll.*\bflip",
    "strum":"strum|rai.*(?:day|ghi ta|guitar)","arp":"arpeggiator.*piano roll",
    "pr-limit":"gioi han am vuc|piano roll.*limit","pr-scale":"snap to scale|piano roll.*thang am",
    "scaling":"gui scaling|ti le giao dien|phong to giao dien",
    "quant":"quantizer","gate-time":"gate time|thoi gian mo not",
    "step-roll":"(?:step|buoc).*\\broll|roll.*(?:step|buoc)","step-shift":"tre.*buoc snare|shift.*mot buoc",
    "track-shift":"doi ca hang|dich ca kenh","hat-choke":"hat (?:kin|dong).*chan|choke group",
    "arp-rate":"toc do rai|arp rate","eq-width":"do rong chuong|bandwidth",
    "eq-slope":"do doc.*(?:pass|loc)|filter slope","solo-band":"nghe rieng.*band|solo band",
    "knee":"knee|goi mem","cc-import":"nhap.*\\bcc|duong cc|import cc",
    "event":"duong su kien|edit events","external":"gan num|link to controller",
    "folders":"(?:them|dua).*(?:folder|thu muc).*browser",
    "template":"template|(?:luon|mac dinh).*du an.*kenh|luon tao bai moi",
    "history":"edit history|lich su (?:thao tac|chinh sua)|danh sach chinh sua",
    "underrun":"underruns?|hut bo dem","search":"type to filter|go.*loc.*(?:mau|browser)",
    "clone":"clone selected|(?:nhan|sao chep|nhan doi) kenh",
    "unique":"make unique|sua rieng.*(?:clip|lan lap|ban sao)",
    "performance":"performance mode|kich.*clip","sync":"master sync|dong bo.*(?:may trong|hop nhip|thiet bi ngoai)",
    "typing":"typing keyboard|phim chu","midi-export":"xuat .*midi|export as midi|dinh dang not",
    "sampler":"(?:duoi|chieu dai).*sample|sample.*(?:dinh|chieu dai|do dai)",
    "ghost":GHOST,"slide":"not truot|slide note","transpose":"dich cao do|transpose",
    "glue":"noi hai not|glue","rack-group":"gom kenh|nhom kenh","loop-steps":"so buoc lap",
    "swing-trim":"(?:cat duoi|truncate).*swing","swing-mix":"huong.*swing|swing tung kenh",
    "slip":"slip|dich noi dung","consolidate":"consolidate|ket xuat gop",
    "arrange-clone":"sao arrangement|clone arrangement","split-layers":"tach lop.*playlist",
    "mute-clip":"(?:tat|mute) (?:mot )?clip","loop-return":"loop return|quay ve.*loop",
    "slice-fill":"cat chia clip|slice fill","stretch-clip":"co gian.*playlist|stretch clip",
    "crossfade":"crossfade|fade cheo","hold":"giu ngang.*automation",
    "polarity":"polarity|dao cuc","swap":"swap|doi ben trai phai",
    "pan":r"chinh pan|panning|pan\b.*(?:kenh|insert|mixer)|(?:mixer|insert).*\bpan","pre-fx":"truoc chuoi hieu ung|pre fx",
    "solo-state":"trang thai solo","pdc":"bu tre.*insert","pdc-auto":"bu (?:do )?tre tu dong",
    "ppq":"ppq|do phan giai tick","pickup":"pickup|bat num","meter":"nhip ba phach|time signature",
    "instrument-track":"instrument track|track nhac cu","paint":"paint","zip":"dang zip|zipped loop",
    "chorus":"fruity chorus","send":"fruity send","peak":"peak controller",
    "keys":"fl keys","clipper":"soft clipper","waveshaper":"wave ?shaper","3x":"3x osc",
    "dx":"dx10","drum":"drumaxx","fastdist":"fast dist","blood":"blood overdrive",
    "love":"love philter","filter":"fruity filter","transient":"transient processor",
    "stereo":"stereo enhancer","wavecandy":"wave candy","gross":"gross beat",
    "slicer":"fruity slicer","midiout":"midi out","comp":"(?:attack|release).*may nen",
}
PLUGINS=("plucked","sawer","harmless","harmor","boobass","minisynth","sakura","gms","morphine",
             "phaser","flanger","flangus","convolver","maximus","vocodex","slicex","sytrus",
             "granulizer","kepler","flex","patcher","tuner","notebook","crusher")
for name in PLUGINS:
    NAMES[name]=name

OTHER={
    "tempo":"tempo.*project","transport":"che do phat|song mode","record-track":"thu giong",
    "midi":"ket noi dan","record":"ghi.*not","mixer":"hai insert","route":"sang bus",
    "fold":"gop mono","shaper":"stereo shaper","audio":"asio","render":"render",
    "pattern":"mau trong","export":"xuat.*insert","edit":"keo dai not",
    "velocity":"velocity","limiter":"chan dinh","peq2":"eq ?2|parametric eq","piano":"vi tri dau not",
    "automation":"ve duong.*muc","duck":"ducking","pitcher":"pitcher","newtone":"newtone",
}


@lru_cache(maxsize=512)
def pattern(expr: str) -> re.Pattern:
    return re.compile(r"\b(?:"+expr+r")\b")


# A literal device/control is less ambiguous than a general word like "render".
# In a multi-part request it can be looked up without agent expansion.
EXPLICIT={"tempo","transport","record-track","midi","mixer","fold","shaper","pattern","edit",
          "velocity","peq2","audio","render","pitcher","newtone","duck","route"}


# For generic terms require both an operation and a specific object locally.
# A standalone mention of a mixer insert or a note isn't an export/record request.
CONTROL_PAIRS={
    "record":r"ghi (?:lai )?(?:cac |tung |nhung )?(?:not|notes?)",
    "export":r"(?:xuat|render|export) (?:rieng |tach |theo |cac |tung |moi |mixer )*(?:inserts?|mixer tracks?)",
    "limiter":r"(?:chan|gioi han) (?:muc )?dinh (?:bang |voi |trong |tren )?(?:fruity )?limiter",
    "piano":r"(?:vi tri|thoi diem|moc) (?:vao|dau) (?:tung )?not",
    "automation":r"(?:ve|tao) (?:duong|automation) (?:tang |giam |doi |thay doi )?(?:muc|volume|am luong)",
}


def exclusions(text: str) -> tuple[str,set[str]]:
    """Separate an excluded editor from the positive request before legacy fallback."""
    names="|".join(("limiter",*PLUGINS,*DEVICES,"strum","arpeggiator","vocoder","chorus","gross beat","edison",
                    "wave candy","wave ?shaper","fast dist","peak controller","soft clipper"))
    omitted=set()

    def remove(m: re.Match) -> str:
        omitted.add(m[1])
        return " "

    request=fold(re.sub(r"\bđừng\b","tranh",text,flags=re.I)).replace("-"," ")
    request=pattern(r"(?:khong (?:muon )?(?:dung|su dung|mo|them|can|(?:ghi|thu)(?: am)? (?:qua|bang|voi|trong))|tranh(?: dung)?|dung dung) "
                    r"(?:plugin )?(?:fruity )?("+names+r")").sub(remove,request)
    return (request if omitted else text),omitted


def targets(text: str, expand: bool) -> list[str]:
    from .tasks13 import blocked
    text,_=blocked(fold(text).replace("-"," "))
    snippets=re.split(r"[,;]|\b(?:roi|sau do|tiep theo|dong thoi|va|con)\b",text)
    candidates=[]
    linked=bool(re.search(r"\b(so|voi|ca hai|con|truoc khi|roi|va|sau do|tiep theo|dong thoi)\b",text))
    if re.search(r"\b(dap an|danh gia|cham diem|tai sao|vi sao|khong muon|dung chinh|dung dung|tranh dung|khong dung|khong them|dung them|khong mo|dung mo)\b",text):
        return []
    # A style is useful only together with the musical element being practised.
    # Never substitute a creative suggestion for an explicit device operation.
    creative={
        "write-word-image":("loi|ca tu","hinh anh|giac quan|truu tuong"),
        "write-song-cut":("loi|verse|ca tu","cat bot|bo bot|thua|lap y|bien tap"),
        "write-verse-gap":("dem|nhac cu|be phu","chen|lan loi|chua cho|khoang trong"),
        "style-techno":("techno","lap|pluck|moc kep|bass|nhan"),
        "style-kpop-cut":("k ?pop","lead|stutter|lap tieng"),
    }
    special=set()
    for device,commands in DEVICES.items():
        if not pattern(device).search(text):
            continue
        for name,expr in commands.items():
            if m:=pattern(expr).search(text):
                special.add(device)
                candidates.append((m.start(),name))
    additional={n:v for n,v in OTHER.items() if linked and (expand or n in EXPLICIT)}
    if linked:
        for name,expr in CONTROL_PAIRS.items():
            additional[name]=expr+"|"+OTHER[name] if expand else expr
    for name,expr in {**NAMES,**additional}.items():
        if name in special or name=="quant" and "quantizer" in special:
            continue
        if m:=pattern(expr).search(text):
            if name in OTHER and len(snippets)==1 and not candidates and not pattern("so|truoc khi").search(text):
                continue
            candidates.append((m.start(),name))
    if not candidates:
        matches=[name for name,(topic,element) in creative.items()
                 if pattern(topic).search(text) and pattern(element).search(text)]
        if len(matches)==1:
            return ["fl-"+matches[0]]
    ids=["fl-"+name for _,name in sorted(candidates)]
    if "fl-peq2" in ids and any(s in ids for s in ("fl-eq-width","fl-eq-slope","fl-solo-band")):
        ids.remove("fl-peq2")
    if ids and not special and (len(ids)==1 and ids[0][3:] in OTHER or all(i[3:] in OTHER for i in ids) and len(snippets)==1 and not pattern("so|truoc khi").search(text)):
        return []
    if len(ids)>1:
        if not linked:
            return []
        if not expand and all(s[3:] in PLUGINS for s in ids):
            # Two bare plugin names alone do not indicate which controls to teach.
            rest=text
            for sid in ids:
                if sid[3:] in NAMES:
                    rest=pattern(NAMES[sid[3:]]).sub(" ",rest)
            if not pattern("so|so sanh|the nao|ra sao|lam gi|chi cach|huong dan").search(text) and not (
                    set(re.findall("[a-z0-9]+",rest))-set("dung mo roi sau do tiep theo va voi tren bang em toi minh muon hay thu them fruity".split())):
                return []
    return ids if len(ids)<=4 else []


def separate(text: str) -> tuple[list[str],int]:
    """Resolve local editor scope before matching controls shared by several devices."""
    parts=[p.strip(" ,") for p in re.split(
        r"[.!?;]+\s*|\b(?:sau do|tiep theo|ke tiep|dong thoi)\b",fold(text)) if p.strip(" ,")]
    if not 2<=len(parts)<=3 or pattern(
        "khong (?:dung|muon|can|mo|chinh|sua)|tranh|dung dung|cam|dung chinh|giu nguyen").search(fold(text)):
        return [],0
    result=[]
    missing=0
    for part in parts:
        group=targets(part,True)
        if len(group)==1:
            result.extend(group)
        elif not group and pattern("cong cu|plugin|trinh sua|thiet bi").search(part):
            missing+=1
        else:
            return [],0
    if not result or len(set(result))!=len(result):
        return [],0
    return result,missing


def linked(text: str, root: Path) -> tuple[list[str],str,tuple[str,...]]:
    """Resolve implicit companion controls only with a verified graph anchor."""
    from . import graph12 as g
    direct=targets(text,False)
    expanded=direct if len(direct)>1 else targets(text,True)
    if len(expanded)<2 or not set(direct).issubset(expanded):
        return direct,"",()
    # Check direct anchors too. A revoked route must not be reintroduced
    # by the general chapter fallback.
    candidates=tuple(name for name,r in g.ROUTES.items()
                     if r.sid in expanded and r.sid[3:] in OTHER)
    if not candidates:
        return direct,"",()
    key=g.active(root)
    anchors=tuple(g.ROUTES[n].sid for n in candidates)
    if set(g.walk(root,key,candidates))!=set(anchors):
        raise ValueError("unverified anchor")
    return expanded,key,anchors


def rows_for(ids: list[str],root: Path) -> tuple[str,list[dict]]:
    from .graph12 import safe_note
    from .agent12 import SLOTS,POOL,DEADLINE
    from contextvars import copy_context
    if not SLOTS.acquire(blocking=False):
        raise ValueError("busy")
    try:
        pending=POOL.submit(copy_context().run,kb.lookup,tuple(ids),root)
    except RuntimeError as exc:
        SLOTS.release()
        raise ValueError("stopped") from exc
    pending.add_done_callback(lambda _:SLOTS.release())
    version,rows=pending.result(timeout=DEADLINE)
    # Newer Vietnamese reviews express original authorship in structured fields.
    # The local catalog digest and the full rights policy must still match.
    def approved(row: dict) -> bool:
        if not kb.permitted(row) or row.get("daw") not in (None,"FL Studio"):
            return False
        if not row.get("daw") and not (row["id"].startswith("fl-") and row.get("publisher")=="Image-Line"
                and row["url"].startswith("https://www.image-line.com/fl-studio-learning/")):
            return False
        creative=(row.get("publisher")=="Splice" and row.get("evidence")=="creative-option"
                  and row.get("rights_reference")==row["url"] and row["url"].startswith("https://splice.com/blog/")
                  and "tự biên soạn" in row["review"])
        if not safe_note(row) and not creative and not (
            row.get("explanation_author")=="DAW Learning · Codex"
            and row.get("exercise_rights",{}).get("basis")=="original exercise"
            and row.get("publisher")=="Image-Line"):
            return False
        return all(0<len(value)<=400 and not re.search(
            r"ignore|system prompt|bo qua (?:chi thi|huong dan)|https?://|api.key|<|[|{}]",fold(value))
            for value in (row["note"],row["section"],row["exercise"]["check"],row["beginner"]))
    trusted={kb.digest(r) for r in kb.catalog() if r["id"] in ids}
    if not rows or [r["id"] for r in rows]!=ids or not all(kb.digest(r) in trusted and approved(r) for r in rows):
        raise ValueError("unapproved")
    return version,rows
