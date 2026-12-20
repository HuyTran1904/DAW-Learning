"""Small typed follow-ups. Resolve against current inputs, never trust cached measurements."""
from math import isfinite
import re

from coach.intent import fold,parse
from .mix_coach import Advice,Claim,Question

METRICS={"mono","peak","bass","level"}
GLOSSARY={
 "mono":("Gộp hai bên thành một tín hiệu để nghe âm nào nhỏ đi.",
         "So mức hiệu dụng RMS của tín hiệu gốc với trung bình hai kênh. Hai bên trái dấu có thể làm âm nhỏ đi.",
         "Cộng từng cặp mẫu trái và phải rồi chia đôi. So RMS của tổng đã chia với RMS gộp của hai kênh, cùng cửa sổ. Chênh lệch không xác định nguyên nhân."),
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


def resolve(q: Question) -> Question:
    text=fold(q.question).strip(" ?!.")
    again=re.fullmatch(r"(?:giai thich lai|noi de hieu hon|vi sao|doan do(?: thi sao)?|neu giam di thi sao|ban truoc)",text)
    if q.context=="ear":
        return q
    if q.previous=="timing" and re.fullmatch(r"(?:(?:em|toi|minh) )?(?:dang lam (?:r&b|rnb)|(?:co )?can quantize het(?: khong)?|hom sau (?:em )?on gi)",text):
        return q.model_copy(update={"question":FOLLOW["timing"]})
    if again:
        if q.previous in METRICS and len(q.marker)==2 and all(isfinite(x) for x in q.marker) and 0<=q.marker[0]<q.marker[1]:
            a,b=q.marker
            metric="LUFS" if q.previous=="level" else q.previous
            return q.model_copy(update={"question":f"{metric} tu {a:.9f} den {b:.9f} giay"})
        if q.previous in FOLLOW and not text.startswith(("doan do","ban truoc")):
            return q.model_copy(update={"question":FOLLOW[q.previous]})
    return q


def teach(r: Advice, q: Question, resolved: Question) -> Advice:
    if q.context=="ear":
        return r
    text=fold(q.question)
    intent=resolved.intent()
    r.topic=(q.previous if r.scope=="missing" else intent.skill or r.scope)
    if r.observations:
        r.topic=r.scope
        if not r.model_id:
            r.mode="Đo trên tệp"
    if r.scope=="missing":
        r.claims=[Claim(kind="unknown",text=r.summary,scope=r.scope,evidence=[])]
        r.reflection="Bạn có thể bổ sung đầu vào nào để kiểm tra lại?"
        return r
    if r.topic=="timing":
        if "quantize" in text:
            r.summary="Chỉ thử căn một nốt vào lưới trên bản sao."
            r.next_action="So bản gốc với bản đã căn. Nếu mất độ nhún, hoàn tác và thử dịch ít hơn."
        elif "hom sau" in text:
            r.summary="Để ngày mai kiểm tra lại bằng một câu bass mới."
            r.next_action="Gõ phách trước khi mở lưới. Đánh dấu nốt nào sớm hoặc muộn rồi đối chiếu."
        elif "r&b" in text or "rnb" in text:
            r.summary="Với R&B, hãy thử nghe pocket giữa kick và bass trước khi sửa."
        r.missing_inputs=["Để đo cần có MIDI, BPM, phách đầu và kiểu swing mong muốn."]
    if not r.explanation and r.topic in GLOSSARY:
        r.explanation=GLOSSARY[r.topic][("new","basic","deep").index(q.level)]
    elif not r.explanation and q.level!="new":
        r.explanation="Đối chiếu với cùng một đoạn, giữ nguyên các biến khác." if q.level=="basic" else "Ghi lại thiết lập ban đầu và so hai lượt theo thứ tự đảo ngược để kiểm tra thiên lệch."
    if not r.reflection:
        r.reflection="Bạn nghe thấy điều gì thay đổi khi quay về bản gốc?"
    r.practice=r.practice or "Thử trong 5 phút trên bản sao. Đổi một yếu tố, nghe lại rồi hoàn tác. Ngày mai kiểm tra bằng đoạn khác."
    ids=[s.id for s in r.sources]
    r.claims=[Claim(kind="observed" if r.observations else "procedure" if intent.kind in {"procedure","device"} else "creative_option",
                    text=r.summary,scope=r.scope,evidence=[o.id for o in r.observations] or ids),
              Claim(kind="creative_option",text=r.next_action,scope=r.scope,evidence=ids)]
    return r
