"""Preserve the original Vietnamese question while matching whole musical concepts."""
from dataclasses import dataclass, replace
from math import isfinite
from functools import lru_cache
import os
import re
import unicodedata


def fold(text: str) -> str:
    return unicodedata.normalize("NFD", text.lower().replace("đ","d")).encode("ascii","ignore").decode()


@lru_cache(maxsize=256)
def whole_pattern(expr: str) -> re.Pattern[str]:
    """Cache only developer-written rules, never a learner question."""
    return re.compile(r"\b(?:"+expr+r")\b")


def action_words(text: str) -> str:
    """Fold actions without treating words like production or suggestion as export."""
    source=unicodedata.normalize("NFC",text).casefold()
    source=re.sub(r"\b(?:sản xuất|đề xuất)\b"," ",source)
    # Preserve "để xuất WAV" (in order to export). Without diacritics,
    # "de xuat" is only a suggestion when a request for guidance follows.
    words=fold(source)
    words=re.sub(r"\b(?:san xuat|de xuat(?=\s+(?:cach|cho|huong|phuong an)\b))\b"," ",words)
    return re.sub(r"\bxuat (?:hien|phat|sac|xu)\b"," ",words)


@dataclass(frozen=True)
class Intent:
    original: str
    skill: str
    kind: str
    source: str = ""
    time: tuple[float,...] = ()
    clarify: str = ""
    personal: bool = False
    quoted: tuple[str, str] | None = None
    interpolated: bool = False


VALUE=r"-?(?:\d+:[0-5]\d|\d+)(?:[.,]\d+)?"
POINT=re.compile(rf"(?:\bgiay\s*({VALUE})|(?<![\w:])({VALUE})\s*(?:s|giay)\b|(?<!\w)(\d+:[0-5]\d(?:[.,]\d+)?))")
RANGE=re.compile(rf"\b(?:tu\s+)?(?:giay\s*)?({VALUE})\s*(?:s|giay)?\s*(?:den|toi|–|-)\s*(?:giay\s*)?({VALUE})\s*(?:s|giay)?\b")


def seconds(raw: str) -> float:
    parts=raw.replace(",",".").split(":")
    return float(parts[-1])+(60*float(parts[0]) if len(parts)>1 else 0)


NON_TIME=re.compile(
    r"(?<![\w:])-?\d+(?:[.,]\d+)?(?:\s*(?:-|den|toi)\s*-?\d+(?:[.,]\d+)?)?"
    r"\s*(?:k?hz|k|db(?:fs|tp)?|bpm|lufs|ms|bits?)\b"
)
BAR=re.compile(r"\bo nhip\s+(?:thu\s+)?(\d+)(?:\s*(?:den|toi|-)\s*(?:o nhip\s+)?(\d+))?\b")
AMBIGUOUS="Chọn một mốc không âm hoặc một khoảng có đầu nhỏ hơn cuối."


def accented_non_drum(text: str) -> bool:
    """A sung voice or a grain alone is not a hi-hat."""
    words=unicodedata.normalize("NFC",text).casefold()
    # Restore the meaning of unaccented vocal phrases without consuming
    # a separate drum reference elsewhere in the question.
    plain = fold(words)
    if (whole_pattern("hat").search(plain)
            and whole_pattern("ngu cung|pentatonic|(?:nam|5) not").search(plain)
            and not whole_pattern("hi[ -]?hat|open hat|closed hat|velocity|channel rack|graph editor|step sequencer|kick|snare|hat roll").search(plain)):
        return True
    other = re.sub(r"\b(?:loi|giong|cau|be) hat\b", " ", plain)
    if other != plain and not re.search(r"\b(?:hat|hi[ -]?hat)\b", other):
        return True
    return bool(re.search(r"\b(?:hạt|hát)\b",words)
                and not re.search(r"\b(?:hat|hi[ -]?hat|velocity|channel rack|graph editor|step sequencer)\b",words))


def _personal_pitch_check(question: str) -> bool:
    """Require a target for judging a take, but allow instructions for transcription."""
    # Preserve the distinction between "phổ" (spectrum) and "phô" (out of tune).
    text = fold(re.sub(r"\bphổ\b", "spectrum", question, flags=re.I))
    singer = r"(?:toi|em|minh)"
    if not re.search(rf"\b(?:{singer} hat|vua hat|(?:giong(?: hat)?|vocal|tieng hat|cau hat|ban thu) (?:cua )?{singer})\b", text):
        return False
    transcription = re.search(r"\b(?:thanh|sang|ra) (?:not )?(?:midi|piano roll)\b", text)
    verdict = re.search(
        r"\b(?:pho|chenh|(?:lech|sai|dung) (?:not|tong|tone|gam|cao do)|cao do (?:dung|sai|lech))\b",
        text,
    )
    if transcription and not verdict:
        return False
    return bool(verdict or re.search(r"\b(?:midi|cao do)\b", text))


INTERSAMPLE = whole_pattern(
    "true[ -]peak|inter[ -]?sample peak|dbtp|dinh noi suy|dinh lien mau|"
    "dinh giua (?:hai|cac) mau|dinh thuc|dinh that"
)


def _review_skill(text: str, q: str) -> str:
    """Distinguish the learner's result from instructions about a named tool."""
    def has(expr: str) -> bool:
        return whole_pattern(expr).search(q) is not None

    if _personal_pitch_check(text):
        return "pitch-check"
    personal = has(
        r"(?:ban thu|ban phoi|mix|bai|file|tep|wav|giong(?: hat)?|vocal|hi[ -]?hat|kick|snare|beat|midi|trong) "
        r"(?:nay|cua (?:em|toi|minh))"
    )
    # "độ lớn" names a metric. Only "đo" asks to measure it.
    request = has(r"kiem tra|do(?! lon)|nghe thu")
    verdict = has(r"co bi|bi .{1,32} khong|co (?!the ).{1,32} khong|bao nhieu|the nao roi")
    # The dash in a standard number such as BS.1770-5 is not a time range.
    timed = POINT.search(q) or (has("giay|s") and RANGE.search(q))
    if not (personal and (request or verdict) or request and timed):
        return ""
    if not verdict and has("cach|lam sao de|huong dan|day em|day minh|muon hoc"):
        return ""
    if has("giong|vocal|loi hat|lead") and has("chim|bi che|khong ro|kho nghe"):
        return "vocal"
    if has("lech nhip|sai nhip|dung nhip|tre phach|lech phach|dung phach|sai phach"):
        return "groove"
    # 'Automation Clip' and 'Peak Controller' name tools, not metrics.
    metrics = re.sub(r"\b(?:automation clip|audio clip|peak controller)\b", " ", q)
    metrics = INTERSAMPLE.sub("peak", metrics)
    checks = [skill for skill, pattern in (
        ("mono", "mono|lech pha|nguoc pha|triet tieu"),
        ("level", "lufs|rms|loudness|do lon"),
        ("peak", "peak|clipping|clip|dinh mau|vo tieng|qua tai"),
    ) if whole_pattern(pattern).search(metrics)]
    if len(checks) > 1:
        return "choose-metric"
    return checks[0] if checks else ""


def preview_control(q: str) -> tuple[str,str] | None:
    """Explicit editor controls only. Avoid overriding requests to measure real audio."""
    def has(expr: str) -> bool:
        return whole_pattern(expr).search(q) is not None
    if (os.getenv("DAW_FL_CONTROLS_PREVIEW")=="1" and not has("giay|file nay|tep nay|do giup|do lai|kiem tra giup")
            and not has("ableton|live [0-9]+|audacity|new ?time|edison|groove pool|cue point|export|xuat|render")):
        if (has("playlist") and has("time markers?|markers?|danh dau|them moc|dat moc|gan moc")
                and not has("loop recording|tempo|time signature|nhip le|ghi am|thu am")):
            return ("marker","fl-playlist")
        if (has("piano ?roll") and has("not|notes?") and has("keo|doi|dich|di chuyen|move")
                and has("sang phai|sang trai|som hon|tre hon|muon hon|earlier|later")
                and not has("mep|canh phai|canh trai|duoi not|keo dai|bo chon|quantize|quantizer|velocity|strum")):
            return ("snap","fl-piano")
        if (has("quantize|quantise|quantizer") and has("start time")
                and not has("end time|sensitivity|do nhay|leave duration|swing|groove|duoi not")):
            return ("quantize","fl-quant")
    return None


def parse(text: str, *, tempo: float|None=None, beats: int|None=None,
          beat_unit: int|None=None, first_beat: float|None=None) -> Intent:
    q=action_words(text.replace("−","-").replace("–","-").replace("—","-")).replace("patern","pattern").replace("automtion","automation")
    def has(expr: str) -> bool:
        return whole_pattern(expr).search(q) is not None
    def lesson(skill: str, source: str, kind: str="procedure") -> Intent:
        return Intent(text,skill,kind,source)
    # A copied numbered chapter such as "12.2.6 Ornament" is not a
    # malformed timestamp. Only a complete, unique public label qualifies.
    if re.match(r"^\s*\d+(?:\.\d+)+\s+\S", text):
        from .exercise_match import matching_label
        from .knowledge import catalog
        if matching_label(text, catalog()):
            return Intent(text, "", "knowledge")
    review = _review_skill(text, q)
    if review in {"groove", "vocal", "pitch-check"}:
        return Intent(text, review, "submission", personal=True)
    if review == "choose-metric":
        return Intent(text, "", "clarify", clarify="Bạn muốn kiểm tra mono, độ lớn hay đỉnh mẫu trước?")
    if review:
        return _timed_intent(text, q, tempo, beats, beat_unit, first_beat, review=review)
    # A learner asking why a complete statement in a card is true may
    # quote words such as "chỗ đó". The passage supplies their referent.
    if has("vi sao|tai sao|giai thich") and len(text.split()) >= 9:
        from .exercise_match import quoted_explanation
        from .knowledge import catalog
        if chapter := quoted_explanation(text, catalog()):
            return Intent(text, "", "knowledge", quoted=chapter)
    if control:=preview_control(q):
        return lesson(*control)
    quant_detail = has("sensitivity|do nhay|gan luoi|gan vach|giu do dai|giu duoi|giu thoi luong|giu truong do|diem ket thuc|leave duration|end time")
    if has("quantize|quantise|quantizer") and not (quant_detail or has("ableton|live 12|swing|groove|newtime|new time")):
        return lesson("quantize","fl-quant")
    eq_control = has("solo|nghe rieng|bandwidth|bw|do doc|slope|gentle|steep|be rong|do rong|thu hep band|mo rong band")
    if has("peq2|peq 2|fruity parametric eq 2") and not eq_control:
        return lesson("eq","fl-peq2")
    # Identify the recording task before matching "MIDI", "pattern" or
    # "automation" alone. The score logger only holds note events.
    # Keep ordinal, key and timing language intact for all other rules.
    # Remove only accented homophones from the recording verb checks.
    verbs = q
    if has("thu"):
        raw = unicodedata.normalize("NFC", text).casefold()
        verbs = action_words(re.sub(r"\b(?:thử|thứ|thư|thù|thủ|thụ)\b", " ", raw))

        # In unaccented questions, require a specific control or an
        # explicit second action. Bare "thu MIDI" still means record.
        verbs = re.sub(
            r"\bthu (?=(?:cong midi out|(?:dung )?midi out|bat (?:midi )?input|"
            r"tao be bang midi|dung (?:strum|pitcher|snap)|chia hop am)\b)",
            "", verbs,
        )

    def recording(expr: str) -> bool:
        return whole_pattern(expr).search(verbs) is not None

    forgot = recording("quen (?:nhan |bam |bat )?(?:record|rec|ghi|thu)")
    sound = recording("micro|mic|ghi am|thu am|audio|wav|giong|vocal")
    notes = has("midi|not|dan|piano|phim|score log|score logger")
    if forgot and sound:
        return Intent(text, "missed-audio", "clarify",
                      clarify="Chưa có bằng chứng âm thanh đã được ghi. Không thể dựng lại bản thu từ lịch sử nốt.")
    if forgot and not notes and not has("automation|thao tac|van num"):
        return Intent(text, "missed-recording", "clarify",
                      clarify="Bạn muốn tìm lại nốt MIDI vừa chơi hay âm thanh từ micro?")
    if has("fl|fruity loops") and recording("ghi|thu|record|rec"):
        # Only ask for a recording source when the question contains no
        # more specific subject. Do not treat "thứ" (ordinal) as "thu".
        words = set(re.findall(r"\w+", q))
        filler = set("em toi minh ban chi giup voi a nhe hay muon can phai lam de bat dau bam nhan "
                     "nut ghi thu record rec trong tren fl studio fruity loops the nao nhu sao cach o dau".split())
        if not words - filler:
            return Intent(text, "record-source", "clarify",
                          clarify="Bạn muốn ghi nốt MIDI, thu micro hay ghi chuyển động của núm?")
    if has("score log|score logger") or ((forgot or has("lay lai not|khoi phuc not")) and notes and not sound):
        return lesson("score-log", "fl-score-log")
    if has("recording precount|recording countdown|precount") or (
        has("dem truoc|dem nguoc|count in|dem (?:vai|may|bon|4|mot|1|hai|2) (?:nhip|phach|o)") and recording("ghi|thu|midi|record|metronome")
    ):
        return lesson("count-in", "fl-count-in")
    if has("initialized controls|init song") or (
        has("automation") and has("xoa|go bo|gia tri cu|khoi tao|nhay ve")
    ):
        return lesson("initial-value", "fl-init")
    knob = has("van num|xoay num|di chuyen num|chuyen dong num|thao tac chuot")
    if knob and has("phim da bam|not da choi|not da bam|phim da nhan") and recording(
        "chi (?:ghi|thu|luu|chep)|dung (?:ghi|luu|thu)|khong (?:ghi|luu|thu)"
    ):
        return lesson("record", "fl-record")
    if knob and has("not|phim dan") and recording("chi (?:lay|ghi|thu) (?:su kien )?not|bo (?:phan )?van num|not (?:dan )?(?:lai )?khong duoc luu|khong (?:giu|luu|ghi) (?:duoc |lai )?not"):
        return lesson("record", "fl-record")
    if recording("thu automation|ghi automation|automation recording filter|recording automation filter") or (
        recording("ghi|thu|record") and knob
    ):
        return lesson("record-control", "fl-record-move")
    importing = (has("nhap|nap|import|mo tep|mo file|keo vao") and
                 (has("midi|file mid|tep mid|cc64|cc") or bool(re.search(r"\.mid\b",q))))
    if (importing and has("cc64|pedal|midi cc|cc automation|realign events")
            and re.search(r"\b(?:khong|dung) (?:xuat|export) midi[,;.]?\s+(?:chi |muon )?(?:nhap|import|nap)\b",q)
            and not has("khong nhap|dung nhap|khong import|dung import")):
        return lesson("import-cc","fl-cc-import")
    importing = importing and not has("xuat|export|render|ban phim|keyboard|midi input")
    if importing and has("cc64|midi cc|cc automation|pedal|realign events|sustain"):
        return lesson("import-cc","fl-cc-import")
    if importing and has("piano roll|pianoroll|not|tep|file|mid|blend|ghi de"):
        return lesson("import-notes","fl-import")
    if has("event editor|event automation|edit events|turn into automation clip|tu dong hoa theo pattern|automation theo pattern") and not has("lfo"):
        return lesson("event-edit","fl-event")
    hold_curve = has("automation|tu dong hoa") and has("hold|nhay bac|giu muc roi nhay|chuyen muc tuc thi")
    delayed_control = has("automation") and has("tre|lech|bu tre|pdc")
    if not (hold_curve or delayed_control) and not has("fruity balance") and not (has("fader") and has("gain|volume|muc|am luong")) and has("automation clips?|automation|tu dong hoa"):
        return lesson("automation","fl-automation")
    if (has("luu|xuat|export|ghi ra|chuyen sang") and re.search(r"\.mid\b",q)
            and not has("wav|mp3|flac|ogg|m4a|audio")):
        return lesson("export","fl-midi-export")
    # Sending written notes to a different program is distinct from
    # rendering stems. A WAV request must still follow the audio route.
    if (has("chuyen|xuat|export|gui|mang|luu") and has("not nhac|cac not|du lieu not|not trong piano roll|phan not|do dai not|truong do not")
            and has("phan mem (?:soan nhac |lam nhac )?khac|daw khac|may khac|chuong trinh khac")
            and not has("wav|mp3|flac|ogg|audio|stem|stems|audacity|ableton|nhap|import")):
        return lesson("export", "fl-midi-export")
    if (has("fl|fl studio|piano roll") and has("not|du lieu not") and has("do dai|truong do")
            and has("nhac cu khac|phan mem khac|daw khac") and has("gui|chuyen|ben kia|xuat")
            and not has("wav|mp3|flac|ogg|audio|stems?|nhap|import")):
        return lesson("export", "fl-midi-export")
    want_files = (has("muon|can|tao|luu|tach|split|lay ra|gui|in tung") and has("wav|mp3|flac|ogg|m4a|file am thanh|tep am thanh|audio file")
                  and has("tung|moi|rieng|tach|split") and has("mixer|inserts?"))
    # Audacity export options have their own manual and terminology.
    if (has("xuat|export|render") or want_files) and not has("audacity"):
        audio = has("wav|wave file|mp3|flac|ogg|m4a|audio file|tep am thanh|file am thanh")
        split = (has("tung|moi|rieng|tach|roi|split|individual|separate|hang loat")
                 and has("kenh|duong|tracks?|inserts?|mixer"))
        if (has("stems?") or split) and (audio or not has("midi")):
            return lesson("stems","fl-export")
        if audio or (has("ca bai|toan bai|bai hoan chinh|full song|ban nhac day du|toan bo bai|toan bo playlist") and not has("midi")):
            return lesson("render","fl-render")
    # A named Piano roll tool is more specific than its target (a pattern,
    # a selection or incoming MIDI). Let retrieval check the DAW and source.
    roll_tool=has("riff machine|chopper|arpeggiator|range pattern|flam tool|claw machine|limit tool|flip (?:horizontally|vertically)|randomizer|scale levels|lfo tool|chord stamp|articulate|quick legato")
    scale_input = (has("ve not|ve dung gam|piano roll|snap|click chuot|bam chuot") and has("ban phim|keyboard|midi")
                   and has("dung gam|sai gam|vao gam|theo gam|theo thang am|vao thang am|ngoai gam|trong gam"))
    moving_knob = (has("patterns?") and has("lap|lap lai") and has("num|knob|tham so")
                   and has("tu chay|tu quay|chuyen dong|tu doi") and not has("lfo"))
    scale_snap=scale_input or has("snap (?:to scale|incoming midi|pr notes)") or (
        has("fl|fl studio|piano roll") and has("theo gam|theo thang am|dung gam|vao gam|theo am giai|vao thang am")
    )
    playback_mode = ((has("pat") and has("song")) or
                     (has("patterns?") and has("bam play|nhan play|chi nghe|chi phat|song mode|che do song")))
    split_pattern = has("split by channel|tach|chia|split") and has("kenh|channels?|nhac cu|tach pattern|chia pattern")
    loop_edit = (has("buoc mo|buoc ao|ghost steps|burn|groove pattern|loop step channels|loop all channels")
                 or (has("kenh trong|hang trong|hang go|kenh ngan|buoc|steps?") and has("chay het|lap|loop")))
    # The word Pattern may identify a control, a composition task or a clip
    # being inspected. Only route a general Pattern request to Find next empty.
    pattern_detail = has("pattern seed|project picker|kenh nao trong pattern|pattern (?:thanh bai|cao do)")
    if not (roll_tool or moving_knob or scale_input or playback_mode or split_pattern or loop_edit or pattern_detail) and has("patterns?") and not has("ableton|pattern toggles|midi|record|ghi|song forms?|arrangement|bo cuc|cau truc|intro|diep khuc"):
        return lesson("pattern","fl-pattern")
    if (has("fl|fl studio") and has("dan|phim|keyboard") and has("nhan|tin hieu")
            and has("khong co tieng|khong keu|khong ra tieng|van im") and not scale_snap):
        return lesson("input","fl-midi","device")
    if not scale_snap and (has("midi|ban phim|keyboard") or (has("controller") and not has("peak controller|formula controller"))):
        if has("tre|latency|delay|buffer"):
            return lesson("latency","fl-audio","device")
        if has("xuat|export"):
            return lesson("export","fl-midi-export")
        if has("pad|kick|hi[ -]?hat|bo trong"):
            return lesson("pads","fl-fpc")
        # Check the input device before capture. An enabled input alone
        # does not imply notes are selected in the recording filter.
        if has("cong nhan|midi input|cong vao|cong midi in") and has("kiem tra|bat|kich hoat|enable") and has("truoc khi"):
            return lesson("input","fl-midi","device")
        if recording("ghi|luu|record|thu"):
            return lesson("record","fl-record")
        if has("input|enable|khong keu|khong co tieng|mat tieng|chuot"):
            return lesson("input","fl-midi","device")
    if not (scale_snap or roll_tool or quant_detail) and has("piano roll|pianoroll"):
        if has("snap|luoi") and not has("keo dai|bo chon|chon vung"):
            return lesson("snap","fl-piano")
        for expr,key in [("bo chon","deselect"),("keo dai|do dai","length"),("to den|chon vung|chon not","select")]:
            if has(expr):
                return lesson(key,"fl-edit")
    if has("hi[ -]?hat|hat") and not has("ableton|groove pool") and not accented_non_drum(text) and has("groove|r&b|rnb|velocity"):
        return lesson("hat","fl-velocity","creative")
    recovery = (has("bass") and has("sau (?:cu )?kick") and has("tro lai|hoi lai|phuc hoi")
                and has("cham|nhanh|decay|peak controller|release"))
    tuning_beats = has("len day dan|so day|chinh day") and has("nhip dap|giao thoa|tieng phong")
    laid_back = has("r&b|r b|rnb|neo soul|pino|palladino") and has("bass|be tram") and has(
        "sau phach|sau nhip|sau kick|vao sau|di sau|choi sau|cham hon trong|cham hon kick|tre hon trong|laid back")
    if has("may dem|may go nhip|click track|metronome") and has("lech dan|tre dan|cham dan|nhanh dan"):
        return lesson("timing","rb-toledo","concept")
    if not (recovery or tuning_beats or laid_back) and has("cham|lech nhip|metronome|sai nhip|dung bpm") and not has("bassline|trap|lo[ -]?fi") and "chấm" not in text.lower() and has("beat|nhip|bpm|bass|metronome"):
        return lesson("timing","rb-toledo","concept")
    # "Cắt nhỏ" refers to the edit size. A quiet headphone cue is
    # about the recording monitor path, not the finished vocal balance.
    editing_take = has("comping|cat nho|ghep (?:nhieu )?take|ghep cau hat")
    cue = has("tai nghe|headphones?|trong tai") and recording("thu|ca si|nguoi hat|hat gong|cue mix")
    backing_level = has("nhac dem|nhac nen|tieng dem") and has("ha|giam|keo xuong|nho xuong")
    if (has("vocal|giong hat|lead") and not (has("reverb|delay") or backing_level)
            and has("chim|nho|khong ro|che") and not (editing_take or cue)):
        return lesson("vocal","pop-bvs","clarify")
    return _timed_intent(text, q, tempo, beats, beat_unit, first_beat, scale_input=scale_input,
                         moving_knob=moving_knob, recovery=recovery)


def _asks_for_instruction(words: str) -> bool:
    """Separate a technique or written example from a request to inspect a render.

    Called only for an otherwise ambiguous metric with no personal review or
    time window. Keep short analysis commands and selected A/B comparisons.
    """
    def has(expr: str) -> bool:
        return whole_pattern(expr).search(words) is not None

    if has("file nay|tep nay|doan nay|ban thu nay|mix nay|bai nay|ban phoi nay|ban [ab]|file [ab]|"
           "cua toi|cua em|cua minh|bai toi|kiem tra giup|do giup|do ho|nghe ho|nghe giup|"
           "clip khong|bi clip|bi meo|bi triet|bi mat bass|sua gi"):
        return False
    if has("tai lieu nao|tieu chuan nao|chuan nao|khuyen nghi nao|cong thuc|thuat toan") or (
            has("khac|phan biet") and has("dinh noi suy|dinh lien mau|true peak|sample peak")):
        return True
    if has("kiem tra|phan tich|so sanh|do (?:rms|lufs|dinh|peak|loudness|do lon|muc|tinh|mono)|"
           "nghe thu|nghe mono|nghe lai|doan da chon|toan tep|ca tep|ca file") and not has(
            "cach nao|cach dung|lam sao de|lam sao so sanh|huong dan|nut nao|tham so nao|o trang nao"):
        return False
    if has("dinh o dau|peak o dau|clip o dau|vi tri nao|o cho nao|doan nao|co bi|co lech pha|"
           "bi vo tieng|qua to|dang do|muc hien tai|bao nhieu db|bao nhieu lufs|con bao nhieu"):
        return False
    if has("hop am|chord|gam truong|gam thu|am giai|quang tam|giai dieu|nhip hat|dau hoa|"
           "not tram|not goc|be tram|bass di xuong|ground bass|cau nhac|doi am|bac nam|"
           "dau cau|voicing|the dao|o nhip|nhac jazz|so la ma|puff|rai tung not|tung nua cung"):
        return True
    if has("plugin|fruity|audacity|librosa|scipy|numpy|web audio|javascript|trinh duyet|"
           "pro [qlcr]|pro mb|pro-[qlcr]|pro-mb|utility|clip quantization|performance mode|"
           "project picker|channel rack|sampler|piano roll|tremolo|spectrum grab|stereo shaper|"
           "browser|ableton|proximity effect|micro dinh huong|hat sat micro|trong live"):
        return True
    if has("lam sao|bang cach nao|cach tinh|cach dat|cach viet|cach chinh|tai sao|vi sao|"
           "de lam gi|nho dau|y nghia|vi du|giai thich|huong dan|cho em cach|nen viet|"
           "khac gi|khac ra sao|khac nhau|nut nao|num nao|tham so nao|co tac dung gi|"
           "muon hoc|thong so nao|chinh gi|chinh dau|viet duong|viet be|"
           "kiem tra bang|phai chang|nen chu y|kieu gi|luc nao cung|dieu khien|trong mixer"):
        return True
    if has("trap|techno|neo soul|r b|rnb|drum and bass") and has(
            "nhip|chu y|viet|trong trap|trong beat|lam nhac|choi|phach|di voi|khoang trong"):
        return True
    return False


def _timed_intent(text: str, q: str, tempo: float | None, beats: int | None, beat_unit: int | None,
                  first_beat: float | None, *, review: str = "", scale_input: bool = False,
                  moving_knob: bool = False, recovery: bool = False) -> Intent:
    """Validate the same listening window for personal checks and general questions."""
    def has(expr: str) -> bool:
        return whole_pattern(expr).search(q) is not None

    def lesson(skill: str, source: str, kind: str = "procedure") -> Intent:
        return Intent(text, skill, kind, source)

    def unclear(reason: str=AMBIGUOUS) -> Intent:
        return Intent(text,"","clarify",clarify=reason)

    # Two explicitly combined tones are an acoustics question. Only a
    # complete pair of nearby pitches is eligible, never a file or time selection.
    if not review and "hz" in q:
        from .interference import SOURCE as BEATS_SOURCE, read_pair
        if read_pair(text):
            return lesson("interference", BEATS_SOURCE, "knowledge")
    # Keep units for retrieval, exclude them only when resolving the listening window.
    q=NON_TIME.sub(" ",q)
    # A son clave direction belongs to the rhythm. Leave separate time
    # selections and ranges with explicit units for the audio parser.
    direction = r"(?:3\s*-\s*2|2\s*-\s*3)"
    q=re.sub(rf"\b((?:son )?clave)\s+{direction}(?![\w:-]|[.,]\d|\s*(?:giay|s)\b)", r"\1", q)
    q=re.sub(rf"(?<![\w:.,-]){direction}\s+((?:son )?clave)\b", r"\1", q)
    # A meter after "ô nhịp" describes its contents. Do not take the
    # numerator as a bar index, even when a tempo map is available.
    q, meters = re.subn(r"\bo nhip\s+[1-9]\d?\s*/\s*(?:1|2|4|8|16|32)\b", "so chi nhip", q)
    # Only ratios attached to a counterpoint term describe voices.
    # Keep any separate listening position (including malformed mm:ss) intact.
    q=re.sub(r"\b(?:doi am|counterpoint)\s+[124]\s*:\s*1(?![\w:]|[.,]\d)", " ", q)
    # A compression ratio has a single 1 after the colon. Preserve mm:ss
    # and unrelated malformed timecodes for explicit clarification.
    if has("ratio|ti le nen|ty le nen|compressor|compression|may nen"):
        q=re.sub(r"(?<![\w:.,-])[1-9]\d*(?:[.,]\d+)?\s*:\s*1(?![\w:]|[.,]\d)", " ", q)
    # Folded "tai" also occurs in "bằng tai" and "tại sao". It only
    # introduces a position here when it actually precedes a number.
    if not has(r"giay|ms|s|o nhip(?: thu)?\s+\d+|(?:tai|tu|den)\s+\d+|luc|mono|stereo|peak|file|tep"):
        q=re.sub(r"(?<![\w/])(?:[1-9]|1[0-9]|[23][0-9])/(?:2|4|8|16|32)(?![\w/])"," ",q)
        q=re.sub(r"\b(?:phach|snare|clap|backbeat) (?:thu )?\d+ va (?:phach )?(?:thu )?\d+\b","phach",q)
    q=re.sub(r"\bbs\s*[.]\s*\d+(?:-\d+)?\b"," ",q)
    # Two chord extensions do not identify two listening positions. Leave
    # independent time codes and any explicit seconds untouched.
    q=re.sub(r"\b(?:hop am|chord) 6 (?:va|voi) 13\b(?![.,:]\d|\s*(?:s|giay)\b)", "chord", q)
    # A second decimal separator must not turn a malformed position
    # into a valid suffix (e.g. 12.2.6 s interpreted as 2.6 s).
    if re.search(r"(?:\bgiay\s*\d+(?:[.,]\d+){2,}|\d+(?:[.,]\d+){2,}\s*(?:s|giay)\b)", q):
        return unclear()
    if has("giay am|thoi gian am"):
        return unclear()
    if re.search(r"(?:^|\s)-\d+:",q) and not RANGE.search(q):
        return unclear()
    # Written names for two beats are a rhythmic pattern. Keep a single
    # ordinal beat, a measure number or any separate time code ambiguous.
    if not has(r"giay|ms|s|o nhip(?: thu)?\s+\d+|tai\s+\d+|luc|mono|stereo|peak|file|tep"):
        q=re.sub(r"\bphach thu hai va (?:phach )?(?:thu )?(?:tu|bon)\b", "phach", q)
    if has("giay thu|phach thu"):
        return unclear("Cho biết mốc giây từ đầu tệp.")
    bar=BAR.search(q)
    points=()
    if bar:
        rest=q[:bar.start()]+" "+q[bar.end():]
        if (not tempo or not beats or beat_unit not in (1,2,4,8,16,32)
                or first_beat is None or first_beat<0 or tempo<=0 or beats<=0):
            return unclear("Cần BPM nốt đen, số chỉ nhịp và thời gian phách đầu của ô 1. Nếu tempo thay đổi, hãy dùng giây.")
        first,last=int(bar[1]),int(bar[2] or bar[1])
        if first<1 or last<first or last>100000 or re.search(r"\d",rest):
            return unclear()
        width=60/tempo*beats*4/beat_unit
        points=(first_beat+(first-1)*width,first_beat+last*width)
    else:
        spans=list(RANGE.finditer(q))
        if len(spans)>1:
            return unclear()
        span=spans[0] if spans else None
        if span and span.start()>0 and q[span.start()-1] in "-.:":
            return unclear()
        rest=q if not span else q[:span.start()]+" "+q[span.end():]
        matches=list(POINT.finditer(rest))
        if len(matches)>1 or (span and matches):
            return unclear()
        if span:
            points=tuple(map(seconds,span.groups()))
        elif matches:
            match=matches[0]
            points=(seconds(next(v for v in match.groups() if v)),)
            rest=rest[:match.start()]+" "+rest[match.end():]
        if (any(t<0 or not isfinite(t) for t in points) or len(points)==2 and points[0]>=points[1]
                or re.search(r"\d:|:\d|[.,]\d|\d+\s*(?:va|hoac)\s*\d+",rest)
                or points and re.search(r"(?:\b(?:va|hoac|toi|den)\s*\d|\d\s+(?:va|hoac)\b|-\s*\d)",rest)):
            return unclear()
    if meters and not points and (review or has("mono|stereo|rms|lufs|peak|tep nay|file nay")):
        return unclear("Số chỉ nhịp chưa cho biết muốn đo ô nào. Nêu số thứ tự ô hoặc khoảng giây.")
    if review:
        return Intent(text, review, "measure", time=points, personal=True)
    # Keep explicit time selections and requests to measure the learner's file.
    if not points and not has("file nay|tep nay|bai cua toi|ban thu cua|bai toi|mix nay|kiem tra giup"):
        if scale_input:
            return lesson("scale-input", "fl-pr-scale")
        if moving_knob:
            return lesson("event-edit", "fl-event")
        if (has("browser") and has("tim|them|thu muc") and has("tieng trong|sample|mau am|thu muc")
                and not has("web|javascript|trinh duyet|webaudio|audiocontext|chrome|firefox|safari|edge")):
            return lesson("sample-folders", "fl-folders")
        if has("diem noi|cho noi|vung chong|crossfade") and has("hai doan|hai track|2 track|2 doan") and has(
            "hut muc|nghe nho|nho di|sut muc|giam am luong"
        ):
            return lesson("crossfade", "aud-crossfade-tracks")
        if recovery:
            if has("compressor|may nen|limiter|release"):
                return Intent(text, "ducking", "knowledge")
            return lesson("ducking", "fl-peak")
    # An editing object is not a request to measure sample peaks. Keep
    # explicit clipping, file and time checks on the measurement path.
    if (not points and has("clips?") and has(
            "slip|audio clip|noi dung clip|mep clip|cat|ghep|di chuyen|keo|playlist|groove pool")
            and not has("bi clip|co clip|clipping|peak|vo tieng|qua tai|file nay|tep nay|kiem tra giup")):
        q = re.sub(r"\bclips?\b", " ", q)
    for expr,key in [(r"mono|pha|stereo|triet","mono"),("bass|kick|808|tram","bass"),
                     ("lufs|loudness|do lon|am luong|rms","level"),("peak|dbtp|clip|clipping|dinh|vo tieng|meo","peak"),
                     ("sua gi|bai toi|ban b|file b","overview")]:
        if has(expr):
            if not points and re.search(r"\b(?:tai|o|giay)\s+\d+\b",q):
                return unclear()
            explain = has("la gi|khai niem|dinh nghia") or (key != "overview" and _asks_for_instruction(q))
            kind="knowledge" if explain and not points else "measure"
            return Intent(text,key,kind,time=points)
    # "của mỗi dự án" describes file organization, unlike "bản thu
    # của tôi". Run this after parsing measurement windows and metrics.
    if (not points and has("ban thu cua (?:moi|tung) (?:du an|project)")
            and has("tach|thu muc|luu|folder")
            and not has("kiem tra giup|tep nay|file nay|nghe nho|bi re|bi loi|cua toi|cua em")):
        return lesson("project-folder", "fl-project-data")
    # "gieo vần để ..." asks about rhyme, not an unspecified "vấn đề".
    # Strip only the local verb phrase. A separate "vấn đề" must still
    # request clarification even if the sentence also contains "vẫn để".
    problem_words = fold(re.sub(r"\bvẫn để\b", "giữ", text.casefold()))
    problem_words = re.sub(r"\bgieo van de\b", "gieo van", problem_words)
    problem_words = re.sub(
        r"\bvan de (?=thang phach|dung phach|nguyen (?:luoi|vi tri|tempo|nhip|toc do)\b)",
        "giu ", problem_words,
    )
    ambiguous_problem = bool(whole_pattern("van de").search(problem_words))
    if not points and (ambiguous_problem or has("ban truoc|tiep nhu cu|cai kia|cho do|cho nay|doan do|nhu vay|no ky|nghe nho|thieu gi|hay hon|kiem tra giup|nen de muc|da sua|do the nao|bai cua toi|ban thu cua")):
        return Intent(text,"","clarify",clarify="Bạn muốn kiểm tra đoạn nào và đang nghe thấy điều gì?")
    return Intent(text,"","measure" if points else "knowledge",time=points)


def request_intent(text: str, goal: str, *,tempo:float|None=None, beats:int|None=None,
                   beat_unit:int|None=None, first_beat:float|None=None) -> Intent:
    intent=parse(text,tempo=tempo,beats=beats,beat_unit=beat_unit,first_beat=first_beat)
    if intent.skill == "peak" and intent.kind == "measure":
        return replace(intent, interpolated=bool(INTERSAMPLE.search(fold(text))))
    if intent.skill!="overview" or intent.clarify:
        return intent
    focus=fold(goal)
    choices=[skill for skill,words in [
        ("mono","mono|stereo|pha"),("level","loudness|lufs|do lon|am luong|rms"),
        ("groove","groove|pocket|nhip|timing|swing"),("vocal","vocal|giong|loi hat|lead"),
        ("peak","peak|dbtp|clipping|dinh"),("bass","bass|kick|808")
    ] if re.search(r"\b(?:"+words+r")\b",focus)]
    if len(choices)>1:
        return replace(intent,kind="clarify",clarify="Bạn muốn kiểm tra mục tiêu nào trước?")
    if not choices:
        return intent
    skill=choices[0]
    return replace(intent, skill=skill, interpolated=skill == "peak" and bool(INTERSAMPLE.search(focus)),
                   kind="submission" if skill in {"groove","vocal"} else "measure")


def window(points: tuple[float,...], start: float, length: float, rate: int) -> tuple[float,float]:
    """Half-open coordinates. Place point on a local half-second cell."""
    if not points:
        return start,length
    t=points[0]
    end=start+length
    if not start<=t<end or (len(points)==2 and points[1]>end+1e-10):
        raise ValueError(f"Ngoài đoạn {start:.3f}–{end:.3f} s.")
    if len(points)==2:
        lo,hi=points
    else:
        lo=max(start,min(start+int((t-start)*2)*.5,end-.5))
        hi=min(end,lo+.5)
    first,stop=round(lo*rate),round(hi*rate)
    if stop-first<round(.5*rate):
        raise ValueError("Đoạn này ngắn hơn cửa sổ đo tối thiểu 0,5 giây.")
    return first/rate,(stop-first)/rate
