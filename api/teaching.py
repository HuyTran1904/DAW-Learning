"""Small typed follow-ups. Resolve against current inputs, never trust cached measurements."""
from math import isfinite
import re
import unicodedata

from coach.exercise_match import discourse_subject
from coach.intent import fold,parse
from coach.mix_examples import LESSONS as LISTENING_PAIRS
from coach.chord_search import ninth_chord
from coach.knowledge import reference, phrases, platforms
from .lesson_plan import comparison_key
from .mix_coach import Advice,Claim,Question

METRICS={"mono","peak","bass","level","intersample"}
RECORD_CHOICES = {
    "recover-source-fl": ("Nốt MIDI", "Âm thanh từ micro"),
    "record-source-fl": ("Nốt MIDI", "Âm thanh từ micro", "Chuyển động núm"),
}
TRANSFER_OPTIONS = {
    "Nghe cả bài · WAV": ("Xuất WAV cả bài từ FL Studio", {"ca bai", "wav", "ban mix", "nghe ca bai"}),
    "Mix lại từng kênh · WAV": ("Xuất WAV từng kênh Mixer từ FL Studio", {"tung kenh", "stems", "tung track", "mix lai"}),
    "Chỉnh nốt · MIDI": ("Xuất nốt MIDI từ FL Studio", {"midi", "chinh not", "not midi"}),
}


def transfer_reply(q: Question) -> str:
    if q.context != "studio" or q.previous != "transfer-fl":
        return ""
    words = " ".join(fold(q.question).strip(" .?!").split())
    words = re.sub(r"^(?:(?:em|minh|toi) )?(?:muon |can |chon )?", "", words)
    for label, (prompt, aliases) in TRANSFER_OPTIONS.items():
        if words == " ".join(fold(label).split()) or words in aliases:
            return prompt
    return ""


def recording_reply(q: Question) -> str:
    """Resolve a short answer only while the corresponding question is pending."""
    if q.context != "studio" or q.previous not in RECORD_CHOICES:
        return ""
    reply = " ".join(fold(q.question).strip(" .?!").split())
    reply = re.sub(r"^(?:(?:em|minh|toi) )?(?:muon |choi bang |dung |la )?", "", reply)
    lost = q.previous == "recover-source-fl"
    if reply in {"midi", "not midi", "ban phim midi", "phim midi", "not dan"}:
        return "Quên bấm Record khi chơi MIDI trong FL" if lost else "Ghi nốt MIDI trong FL"
    if reply in {"mic", "micro", "microphone", "am thanh tu micro", "giong hat", "thu mic", "vocal"}:
        return "Quên bấm Record khi thu micro trong FL" if lost else "Thu micro vào Playlist của FL"
    if not lost and reply in {"van num", "chuyen dong num", "automation", "xoay num"}:
        return "Ghi chuyển động núm bằng chuột trong FL"
    return ""


GLOSSARY={
 "mono":("Gộp hai bên thành một tín hiệu để nghe âm nào nhỏ đi.",
         "So mức hiệu dụng RMS của tín hiệu gốc với trung bình hai kênh. Hai bên trái dấu có thể làm âm nhỏ đi.",
         "Cộng từng cặp mẫu trái và phải rồi chia đôi. So RMS của tổng đã chia với RMS gộp của hai kênh, cùng cửa sổ. Chênh lệch không xác định nguyên nhân."),
 "intersample":("Giữa hai mẫu đã lưu, sóng có thể lên cao hơn. Đỉnh nội suy là ước tính mức cao đó.",
                "So đỉnh của các mẫu gốc với đỉnh nội suy trên lưới dày gấp bốn lần, trong cùng một đoạn.",
                "Đỉnh nội suy dùng bộ lọc đa pha và lưới 4×. Hai mức đều tính theo biên độ tuyệt đối lớn nhất trên các kênh."),
 "peak":("Đỉnh mẫu là điểm cao nhất theo độ lớn tuyệt đối trong đoạn.",
         "So đỉnh mẫu với mức toàn thang. Mức sát trần chưa chứng minh nghe thấy méo.",
         "dBFS được tính từ biên độ mẫu tuyệt đối lớn nhất. Chưa nội suy để ước lượng true peak."),
 "timing":("Pocket là cảm giác các bè ăn khớp, kể cả khi một bè đi hơi sau phách.",
           "So khoảng cách giữa đầu nốt bass và phách qua nhiều ô nhịp để phân biệt độ trễ với nhấn nhá.",
           "So độ lệch trung vị, độ phân tán và xu hướng trôi theo thời gian trước khi đổi lưới đích."),
 "hat":("Velocity là lực đánh nốt. Thử nghe độ nhấn thay đổi.",
        "Đổi lực xen kẽ trong khi giữ nguyên vị trí nốt.",
        "Velocity có thể điều khiển cả âm sắc tùy nhạc cụ. So cùng bộ tiếng trước khi dịch thời điểm."),
}
FOLLOW={
 "timing":"Bass chậm dù đúng BPM","record":"ghi nốt MIDI","input":"MIDI input",
 "pattern":"thêm Pattern","automation":"automation clip","hat":"hi-hat groove",
 "latency":"MIDI bị trễ","pads":"pad MIDI","select":"chọn nốt piano roll"
}

_EXAMPLE_REQUEST = (
    r"\b(?:(?:hay |va |roi )?(?:cho|lay|kem|neu|them|dua ra|dua|dung) "
    r"(?:(?:minh|em|toi|mot|vai|them) )*)?vi du (?:that |cho )?(?:de hieu|don gian)"
)
_EXAMPLE = re.compile(_EXAMPLE_REQUEST + r"(?: (?:nhe|nha|di|voi|a|hon|thoi))*[.!? ]*$")
_ABOUT = re.compile("^" + _EXAMPLE_REQUEST + r" (?:ve|cho|cua) +")


def explicit_subject(text: str) -> str:
    """Separate an optional example request from a question with its own subject."""
    original = unicodedata.normalize("NFC", text).strip()
    words = fold(original)
    if about := _ABOUT.match(words):
        # Retain note names, accents and accidentals in the new subject.
        start = about.end()
        if fold(original[:start]) == about.group() and original[start:].strip():
            return original[start:]
    match = _EXAMPLE.search(words)
    if not match:
        return text
    prefix = words[:match.start()]
    filler = set("em minh toi thay oi anh chi co the giup xin hay vui long cho lay vi du noi lai "
                 "giai thich mot cach de hieu hon don gian chua kho lam va kem them duoc khong".split())
    if not set(re.findall(r"\w+", prefix)) - filler:
        return text
    # fold() may drop notation or non-ASCII characters. Locate the suffix
    # from the end without changing the original spelling of the question.
    tokens = list(re.finditer(r"\S+", original))
    count = len(words[match.start():].split())
    if count >= len(tokens):
        return text
    start = tokens[-count].start()
    if fold(original[start:]) != words[match.start():]:
        return text
    return original[:start].rstrip(" ,") or text


def followup(q: Question) -> str:
    """Identify a discourse act, keeping explicit new evidence requests intact."""
    if q.context=="ear":
        return ""
    text=discourse_subject(fold(explicit_subject(q.question)))
    if text.strip(" .?!") == "nghe vi du a/b":
        return "listen"
    if re.search(r"\d|\b(?:mono|lufs|peak|stereo|midi|vocal|file|ban [ab]|bass|kick|tempo)\b",text):
        return ""
    # An explicit application can qualify a follow-up, but a fresh request
    # with a named application should still go through retrieval.
    if not q.previous and platforms(phrases(q.question)):
        return ""
    if q.previous=="timing" and not q.intent().personal:
        if re.search(r"\b(?:quantize|quantise|luoi|rnb|r&b|swing|pocket)\b",text):
            return "variation"
    for kind,expr in (
        ("simplify","chua hieu|kho hieu|don gian|de hieu|giai thich lai"),
        ("reason","tai sao|vi sao|ly do|nguyen nhan"),
        ("review","ngay mai|hom sau|on lai"),
        ("repair","doan do|cho do|ban truoc|nhu vay|neu giam|sua the nao|lam tiep"),
    ):
        if re.search(r"\b(?:"+expr+r")\b",text):
            # Don't mistake an explicit switch of subject for a reference.
            if kind=="reason":
                generic=set("thay oi nhung the vay tai sao vi ly do lai nhu nay la gi a ha em no co duoc khong nguyen nhan dieu".split())
                if set(re.findall("[a-z]+",text))-generic:
                    return ""
            intent=parse(q.question)
            if intent.quoted or intent.source or intent.skill or re.search(r"\b(?:hop am|gam|giai dieu|fruity|compressor|reverb|delay|eq|synth|tiet tau|be rieng|quang|hook|swing|motif|mo tip|mix|ky hieu|trong bai)\b",text):
                return ""
            return kind
    return ""


def resolve(q: Question) -> Question:
    if reply := recording_reply(q) or transfer_reply(q):
        return q.model_copy(update={"question": reply, "marker": []})
    act=followup(q)
    if not act:
        if q.context != "ear" and (subject := explicit_subject(q.question)) != q.question:
            return q.model_copy(update={"question":subject, "level":"new"})
        return q
    changes={"level":"new"} if act=="simplify" else {"level":"deep"} if act=="reason" else {}
    if act == "listen":
        if not q.previous.startswith("ref-") or (
            q.previous[4:] not in LISTENING_PAIRS and not ninth_chord(q.symbol, q.previous[4:])
        ):
            return q
        changes["local"] = False
    if q.previous in METRICS and len(q.marker)==2 and all(isfinite(x) for x in q.marker) and 0<=q.marker[0]<q.marker[1]:
        a,b=q.marker
        metric={"level":"LUFS", "intersample":"true peak"}.get(q.previous, q.previous)
        return q.model_copy(update={**changes,"question":f"{metric} tu {a:.9f} den {b:.9f} giay"})
    if q.previous in FOLLOW:
        return q.model_copy(update={**changes,"question":FOLLOW[q.previous]})
    if q.previous.startswith("ref-"):
        return q.model_copy(update={**changes,"question":"ôn kiến thức"})
    return q


def teach(r: Advice, q: Question, resolved: Question) -> Advice:
    if q.context=="ear":
        return r
    text=fold(q.question)
    intent=resolved.intent()
    r.topic=r.topic or (q.previous if r.scope=="missing" else intent.skill or r.scope)
    if r.scope=="knowledge" and r.sources and r.topic not in FOLLOW and not r.demo_seconds:
        key=reference(r.sources[0].id.split(":",1)[0],r.sources[0].section)
        if len(r.sources)==2 and r.model_id:
            key=comparison_key([s.id.split(":",1)[0] for s in r.sources])
        if re.fullmatch("[a-z0-9-]{1,48}",key):
            r.topic=key
    if r.observations:
        if r.topic != "intersample":
            r.topic=r.scope
        if not r.model_id:
            r.mode="Đo trên tệp"
    if r.scope=="missing":
        r.claims=[Claim(kind="unknown",text=r.summary,scope=r.scope,evidence=[])]
        if r.choices:
            return r
        if (intent.personal or q.previous in RECORD_CHOICES or q.previous == "transfer-fl" or intent.skill in {"missed-audio", "missed-recording"}
                or (q.previous and platforms(phrases(q.question)))):
            r.topic=""
        r.reflection=r.reflection or "Bạn có thể bổ sung đầu vào nào để kiểm tra lại?"
        return r
    if r.topic=="timing":
        if re.search("quanti[sz]e|luoi",text):
            r.summary="Chỉ thử căn một nốt vào lưới trên bản sao."
            if re.search("khong muon|khong dung|khong can",text):
                r.summary="Giữ nguyên vị trí nốt. Thử nhấn nhẹ hơn trên phách yếu rồi nghe lại."
                r.next_action="So hai lượt cùng nhịp và nghe độ nhún khi đổi lực đánh."
            else:
                r.next_action="So bản gốc với bản đã căn. Nếu mất độ nhún, hoàn tác và thử dịch ít hơn."
        elif followup(q)=="review":
            r.summary="Để ngày mai kiểm tra lại bằng một câu bass mới."
            r.next_action="Gõ phách trước khi mở lưới. Đánh dấu nốt nào sớm hoặc muộn rồi đối chiếu."
        elif "r&b" in text or "rnb" in text:
            r.summary="Với R&B, hãy thử nghe pocket giữa kick và bass trước khi sửa."
        r.missing_inputs=["Để đo cần có MIDI, BPM, phách đầu và kiểu swing mong muốn."]
    if not r.explanation and r.topic in GLOSSARY:
        r.explanation=GLOSSARY[r.topic][("new","basic","deep").index(resolved.level)]
    elif not r.explanation and q.level!="new":
        r.explanation="Đối chiếu với cùng một đoạn, giữ nguyên các biến khác." if q.level=="basic" else "Ghi lại thiết lập ban đầu và so hai lượt theo thứ tự đảo ngược để kiểm tra thiên lệch."
    if not r.reflection:
        r.reflection="Bạn nghe thấy điều gì thay đổi khi quay về bản gốc?"
    r.practice=r.practice or "Thử trong 5 phút trên bản sao. Đổi một yếu tố, nghe lại rồi hoàn tác. Ngày mai kiểm tra bằng đoạn khác."
    ids=[s.id for s in r.sources]
    r.claims=[Claim(kind="observed" if r.observations else "procedure" if intent.kind in {"procedure","device"} else "creative_option",
                    text=r.summary,scope=r.scope,evidence=[o.id for o in r.observations] or ids),
              Claim(kind="creative_option",text=r.next_action,scope=r.scope,evidence=ids), *r.claims]
    return r
