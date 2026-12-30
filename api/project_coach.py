"""Offline teaching for the project notebook. No learner content leaves the host."""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import TYPE_CHECKING

from .classroom import Model
from .selfstudy import catalog

if TYPE_CHECKING:
    from coach.teacher15 import Packet
    from .projects16 import WorkData, WorkVersion


@dataclass(frozen=True)
class Exercise:
    title: str
    unit: str
    alternative: str
    term: str
    example: str
    causes: tuple[str, str]
    edit: str
    check: str
    rescue: str
    transfer: str
    request: str


CASES = {
    "voice": Exercise(
        "Chữ cuối bị chìm", "I06.06", "A05.04",
        "Send đưa một phần giọng sang đường vang. Đuôi vang là phần còn ngân khi ngừng hát.",
        "Ngân hết câu rồi ngắt. Nghe xem âm nào còn kéo qua phụ âm cuối.",
        ("Đuôi vang có thể kéo qua chữ cuối.", "Nốt đệm có thể trùng lúc phát âm."),
        "Giữ nguyên giọng khô. Trong Mixer của FL Studio, thử giảm riêng lượng giọng gửi vào reverb ở câu đó bằng đường tự động hóa.",
        "Chữ cuối có rõ hơn không? Ở câu đối chứng, giọng còn chiều sâu và điệp khúc còn rộng không?",
        "Hoàn tác đường gửi. Giữ nguyên vang, thử rút một nốt đệm gần chữ cuối để phân biệt hai khả năng.",
        "Với câu hát mới, giữ độ rộng bằng cách để khoảng nghỉ cho bè đáp.",
        "Ca sĩ muốn gần hơn nhưng không muốn điệp khúc hẹp đi. Hỏi ưu tiên nào cần giữ."),
    "clap": Exercise(
        "Đếm và tìm tiếng vỗ", "F01.01", "F04.05",
        "Phách là nhịp đếm đều. Ô ở đây gồm bốn phách.",
        "Đếm đều qua ô ba. Ở ô bốn, tắt tiếng vỗ cuối rồi đếm cả khi im.",
        ("Bạn có thể mất mốc khi vòng quay lại.", "Trống trầm có thể hút sự chú ý."),
        "Chỉ đổi một tiếng vỗ ở B. Nghe ẩn tên rồi chỉ đúng phách. Bấm lại cùng ô để hoàn tác.",
        "Bạn chỉ được phách đổi hay chỉ thấy khác? Gõ tay qua chỗ nghỉ và kiểm xem còn giữ nhịp không.",
        "Gõ theo trống trầm, đọc số phách thành tiếng rồi thử lại khi giấu hướng dẫn.",
        "Đổi tiếng vỗ ở phách khác và thử chỉ vị trí mà không nhìn lưới.",
        "Bạn chơi cùng muốn khoảng nghỉ nhưng vẫn dễ đếm vào đầu vòng. Giữ điểm tựa nào?"),
    "loop": Exercise(
        "Từ vòng lặp đến điệp khúc", "P06.04", "P06.07",
        "Loop là một đoạn phát lặp. Câu dẫn đưa tai đến điệp khúc.",
        "Gõ nhịp đều. Ngừng ngân phần đệm ngay trước khi hát lại ý chính.",
        ("Mật độ đệm có thể giống nhau qua điểm chuyển.", "Ý chính có thể xuất hiện quá sớm."),
        "Trong Playlist FL Studio, tách riêng đoạn đệm ngay trước điệp khúc trên bản sao. Tắt đúng đoạn đó, giữ trống và điệp khúc.",
        "Điệp khúc nổi hơn hay câu dẫn bị đứt? Ở lần chuyển không sửa, nhịp vào có còn liền?",
        "Bật lại đệm, thử lùi riêng lúc vào của ý chính. Gõ qua điểm chuyển để so với cách trước.",
        "Dùng vòng khác. Mở khoảng trống trước đoạn kết mà vẫn giữ đà.",
        "Nghệ sĩ muốn vào điệp khúc sớm nhưng giữ đủ lời dẫn. Bạn sẽ nhường chỗ ở đâu?"),
    "bass": Exercise(
        "Tách kick và bass", "P03.05", "I06.05",
        "Kick là trống trầm. Bass là đường nốt trầm, có thể ngân qua tiếng trống sau.",
        "Gõ tay rồi ngân một tiếng trầm. Ngắt tiếng ngân ngay trước lần gõ sau.",
        ("Nốt trầm có thể kéo qua cú kick.", "Phần đầu hai âm có thể rơi cùng lúc."),
        "Trong Piano roll FL Studio của bass, giữ nguyên kick, cao độ và điểm vào. Kéo đuôi một nốt bass ngắn lại tại chỗ nghi chồng.",
        "Kick có rõ hơn hay bass mất đà? Gõ thêm một ô không sửa để so độ liền.",
        "Trả nốt về độ dài cũ. Dịch riêng điểm vào một nốt bass, giữ độ dài, rồi so cảm giác nhịp.",
        "Dùng nhịp trống khác. Chọn một nốt cần ngân và một khoảng để trống trầm đi qua.",
        "Khách muốn trầm liền hơn nhưng kick vẫn dễ đếm. Bạn sẽ giữ đuôi ở đâu?"),
    "harmony": Exercise(
        "Độ căng giữa giai điệu và bè", "F03.03", "A01.01",
        "Bè đệm là đường nốt hỗ trợ giai điệu. Căng có thể là chủ ý.",
        "Ngân nốt chính rồi nghe riêng bè đi tới nốt kế. Ghi tên hai nốt cùng lúc từ Piano roll.",
        ("Một nốt bè có thể tạo độ căng mong muốn.", "Cách bè đi sang nốt sau có thể khiến câu khó ngân."),
        "Trong Piano roll FL Studio, giữ giai điệu. Từ cặp nốt bạn ghi, thử đưa một nốt đệm về nốt hợp âm gần đó. Giữ vị trí và độ dài.",
        "Còn cảm giác chờ đợi có chủ đích không? So câu khác để kiểm đường đi của bè.",
        "Trả nốt đệm về cao độ cũ, thử rút đuôi riêng nốt đó. Nếu câu mất sức hút, thử giữ căng.",
        "Đổi sang câu có giai điệu đi xuống. Giữ chủ ý căng rồi giải thích cách bè dẫn về chỗ nghỉ.",
        "Nghệ sĩ muốn câu dễ hát hơn mà không mất bất ngờ. Bạn sẽ giữ nốt nào?"),
    "level": Exercise(
        "Nghe công bằng khi khác âm lượng", "F05.05", "I07.01",
        "RMS ước lượng năng lượng vùng chọn. Hai đoạn cùng RMS có thể vẫn khác độ lớn cảm nhận.",
        "Chọn một câu có tiếng ở cả hai bản. Hạ bên nghe lớn hơn, giữ nguyên tệp.",
        ("Chênh mức có thể làm một bản nổi hơn.", "Độ rõ đầu âm có thể vẫn khác sau khi cân."),
        "Mở Mức nghe và số đo vùng chọn. Cân thử theo RMS, tinh chỉnh bằng tai rồi Nghe ẩn tên. Đặt lại mức nghe khi xong, không xuất đè WAV.",
        "Sau cân mức bạn còn chỉ được tiếng khác ở đâu? Kiểm câu khác xem có mất chi tiết nhỏ.",
        "Đổi đoạn có cả tiếng nhỏ lẫn tiếng mạnh, cân lại rồi đảo thứ tự. Chưa rõ thì giữ cả hai.",
        "Dùng cặp xuất khác. So ẩn tên đoạn thưa và đoạn dày sau khi cân mức.",
        "Khách thích bản to hơn. Bạn sẽ cho họ nghe lại thế nào để tách sở thích khỏi chênh mức?"),
}
OUTCOMES = ("Tốt hơn", "Kém hơn", "Có đánh đổi", "Chưa phân biệt được")
LEVELS = ("Từng bước", "Ít gợi ý", "Tự làm")


class PracticeEvidence(Model):
    source: str
    text: str
    reference: str
    limit: str
    check: str


class PracticeTopic(Model):
    code: str
    title: str


class PracticeGuide(Model):
    scene: str
    suggested: str
    topics: list[PracticeTopic]
    title: str
    term: str
    example: str
    evidence: list[PracticeEvidence]
    missing: str
    hypotheses: list[str]
    action: str
    compare: str
    retry: str
    transfer: str
    request: str
    next_unit: str
    next_goal: str
    skill: str
    reason: str
    unresolved: str
    status: str
    can_finish: bool


def values(data: WorkData) -> dict[str, str]:
    return {x.key:x.value.strip() for x in data.answers if x.value.strip()}


def scenario(kind: str, v: dict[str, str]) -> str:
    if v.get("coachScene") in CASES:
        return v["coachScene"]
    if kind == "beat":
        return "clap"
    aim = v.get("coachAim","").lower()
    for key,terms in (("level",("to hơn","lớn hơn","âm lượng","rms")),("bass",("bass","kick")),
                      ("harmony",("bè","nốt","hợp âm")),("voice",("giọng","chữ","lời","vocal")),
                      ("loop",("loop","vòng","điệp khúc"))):
        if any(t in aim for t in terms):
            return key
    return "voice" if kind=="brief" else "loop"


def anchors(kind: str, data: WorkData) -> tuple[list[str], list[str]]:
    v = values(data)
    if kind == "beat":
        return [], []
    if kind == "brief" and v.get("coachPair", "C" if data.stage==4 else "AB") == "C":
        return ["B" if v.get("take") == "Giữ B" else "A","C"], [v.get("changed",""),v.get("control","")]
    return ["A","B"], [v.get("region" if kind=="brief" else "marker",""),v.get("coachControl","")]


def evidence_key(kind: str, data: WorkData) -> tuple[object, ...]:
    from .projects16 import marker
    v = values(data)
    roles, points = anchors(kind, data)
    return (scenario(kind,v), tuple(data.pads), tuple(roles), tuple(marker(m) for m in points),
            tuple(sorted((w.slot,w.digest,w.rate,w.seconds) for w in data.waves if w.slot in roles)),
            tuple(v.get(k) for k in (("offsetC","offsetControl","lengthC") if "C" in roles else ("offsetB","coachOffset","lengthAB"))))


def missing_data(kind: str, data: WorkData) -> str:
    from .projects16 import marker
    v = values(data)
    roles, points = anchors(kind,data)
    if not v.get("coachAim"):
        return "Bạn muốn thay đổi điều gì?"
    scene = scenario(kind,v)
    if not roles:
        moved = [str(i+1) for i,pad in enumerate(data.pads) if pad != i%2]
        if len(moved)!=1:
            return "Đổi đúng một tiếng vỗ ở ô cuối."
        if not v.get("blindNote","").startswith(f"Ô 4 · phách {moved[0]} ·"):
            return "Nghe ẩn tên và ghi phách bạn nhận ra trước khi xem kết quả."
        return ""
    if roles[-1]=="C" and v.get("take") not in ("Giữ A","Giữ B"):
        return "Chọn bản A hoặc B làm nền trước khi so với C."
    for i,slot in enumerate(roles):
        wave = next((w for w in data.waves if w.slot==slot),None)
        limit = min(90.,wave.seconds) if wave else 90.
        offsets = ("offsetC","offsetControl") if roles[-1]=="C" else ("offsetB","coachOffset")
        times = [marker(v.get(offsets[j],t) if i else t) for j,t in enumerate(points)]
        if not 0 <= times[0] <= limit-.25:
            return f"Ở đoạn nào? Chọn mốc m:ss trước cuối bản {slot}."
        if not 0 <= times[1] <= limit-.25 or times[0] == times[1]:
            return f"Chọn mốc đối chứng khác trước cuối bản {slot}."
        if wave and wave.peak==0:
            return f"Bản {slot} im lặng. Kiểm tra tuyến Master, xuất lại rồi mở cùng đoạn."
    if scene=="harmony" and len(re.findall(r"(?<!\w)(?:[A-G]|Đô|Rê|Mi|Fa|Sol|La|Si)[#b♭♯]?\d?(?!\w)",v.get("coachNotes",""),re.I))<2:
        return "Xác định nốt chính và nốt bè cùng lúc từ MIDI hoặc người chơi. Stereo chưa xác định được hai nốt."
    if scene=="level":
        if not all(any(w.slot==s for w in data.waves) for s in roles):
            return "Chọn hai WAV cùng câu có tín hiệu để so ẩn tên, giữ nguyên bản gốc."
        offset="offsetC" if roles[1]=="C" else "offsetB"
        heard_at=f"{roles[0]} · {marker(points[0])} giây / {roles[1]} · {marker(v.get(offset,points[0]))} giây · "
        if not v.get("blindNote","").startswith(heard_at) or v.get("coachBalanced")!="Đã so cùng mức":
            return "Cân mức nghe, ghi lượt ẩn tên rồi xác nhận đã so cùng mức."
        return ""
    if not v.get("coachAccess"):
        return "Bạn còn project để sửa từng kênh hay chỉ có stereo?"
    if v.get("coachAccess") != "Có project":
        return "Chỉ nghe stereo. So cùng câu ở mức nhỏ, ghi điều chưa tách được và xin project trước khi chỉnh từng kênh."
    return ""


def guide(kind: str, data: WorkData, revision: int) -> PracticeGuide:
    v = values(data)
    scene = scenario(kind,v)
    task = CASES[scene]
    unit = task.alternative if v.get("coachOther")=="yes" else task.unit
    lesson = catalog()[unit]
    roles, points = anchors(kind,data)
    missing = missing_data(kind,data)
    result = v.get("coachResult","")
    retry = result in OUTCOMES[1:]
    check = task.check
    evidence: list[PracticeEvidence] = []
    reference = ("Nháp sau bản " + str(revision) if revision else "Nháp đầu") + " · " + ("/".join(roles) or "Ô cuối")
    if points and all(points) and not missing.startswith(("Chọn mốc","Ở đoạn")):
        reference += " · " + " / ".join(points)
    if scene=="harmony" and v.get("coachNotes"):
        evidence.append(PracticeEvidence(source="Nốt bạn ghi", text=v["coachNotes"],reference=reference,
            limit="Chưa kiểm tra MIDI.",check="Đọc lại đúng hai nốt cùng lúc trong Piano roll trước khi đổi bè."))
    if v.get("coachHeard"):
        evidence.append(PracticeEvidence(source="Bạn mô tả", text=v["coachHeard"],reference=reference,
            limit="Cảm nhận cá nhân, chưa xác định nguyên nhân.",check=check))
    for wave in data.waves:
        if wave.slot in roles:
            evidence.append(PracticeEvidence(source="Số đo trong sổ", text=f"{wave.slot} · {wave.seconds:.2f} s · đỉnh mẫu {wave.peak:.3f} FS",
                reference=reference, limit="Toàn tệp, không tách giọng hoặc từng nhạc cụ.",check="Mở cùng mốc trong Playlist, so hai hướng cùng mức."))
    for i in (1,2):
        prefix = f"r{i}_"
        if v.get(prefix+"target") and v.get(prefix+"ab"):
            evidence.append(PracticeEvidence(source="Phiếu do bạn nhập",text=v[prefix+"ab"],reference="Bản "+v[prefix+"target"],
                limit="Chỉ áp dụng cho bản trên, chưa xác minh.",check="Đề nghị người nghe chỉ mốc trước khi xem lựa chọn của bạn."))
    if v.get("coachLevel")=="Tự làm" and not v.get("coachRequest") and not missing:
        missing="Ở bước Thử sửa, trả lời yêu cầu phát sinh và giải thích điều bạn muốn giữ."
    ready = bool(v.get("coachDecision") in ("Giữ","Bỏ","Thử tiếp") and not missing and result in OUTCOMES and all(v.get(k) for k in
        ("coachGuess","coachHeard","coachChange","coachDecision","coachReason")))
    unresolved = "Chưa có kết quả nghe lại. Hãy mô tả trước khi chọn."
    if result:
        unresolved = {
            "Tốt hơn":"Đối chiếu thêm một đoạn trước khi hứa giao.",
            "Kém hơn":"Mục tiêu ban đầu còn mở. Trở về bản gốc trước khi thử biến khác.",
            "Có đánh đổi":"Hỏi khách điều nào cần giữ trước khi thử tiếp.",
            "Chưa phân biệt được":"Chưa có căn cứ để chọn bản mới. Đổi thứ tự nghe.",
        }.get(result,unresolved)
        if scene=="voice" and result=="Có đánh đổi" and (v.get("after","").startswith("Quay lại") or v.get("coachDecision")=="Bỏ"):
            unresolved="Nếu giữ bản cũ để giữ không gian thì yêu cầu rõ chữ cuối vẫn chưa được giải quyết. Hỏi ca sĩ mức ưu tiên rồi thử bớt phần đệm trên bản sao."
    return PracticeGuide(scene=scene,suggested=scenario(kind,{"coachAim":v.get("coachAim","")}) if v.get("coachAim") else scene,
        topics=[PracticeTopic(code=k,title=x.title) for k,x in CASES.items() if (kind=="beat")== (k=="clap")],title=task.title,term=task.term,
        example=task.example,evidence=evidence,missing=missing,hypotheses=list(task.causes),
        action=missing or task.edit,compare=check,retry=task.rescue if retry else "",
        transfer=task.transfer,request=task.request,next_unit=unit,next_goal=lesson.goal,
        skill=catalog()[task.unit].legacy[0],reason=f"Bạn đang kiểm {task.title.lower()}. " + lesson.listen,
        unresolved=unresolved,can_finish=ready,status="Chưa đủ dữ liệu" if missing else "Tự báo · chưa chấm kỹ năng")


def validate_turn(kind: str, data: WorkData, past: list[WorkData]) -> None:
    v = values(data)
    turn = v.get("coachId")
    if not turn:
        if any(k.startswith("coach") for k in v):
            raise ValueError("missing attempt")
        return
    if (kind not in ("beat","demo","brief") or not re.fullmatch("[a-f0-9-]{36}",turn)
            or v.get("coachLevel") not in LEVELS or v.get("coachScene") not in CASES
            or (kind=="beat")!=(v.get("coachScene")=="clap")
            or v.get("coachResult") and v["coachResult"] not in OUTCOMES):
        raise ValueError("invalid practice attempt")
    previous = values(past[-1]) if past else {}
    if v.get("coachPage","0") not in tuple(map(str,range(6))) or v.get("coachPair","AB") not in ("C","AB"):
        raise ValueError("invalid practice step")
    if "coachRef" in v:
        if v["coachRef"]==str(len(past)+1):
            plan = guide(kind,data,len(past))
            if v.get("coachDecision") not in ("Giữ","Bỏ","Thử tiếp") or not plan.can_finish or v.get("coachSkill")!=plan.skill or v.get("coachNext")!=plan.next_unit:
                raise ValueError("incomplete observation")
        elif (v["coachRef"]!=previous.get("coachRef") or turn!=previous.get("coachId")
              or any(v.get(k)!=previous.get(k) for k in ("coachResult","coachDecision","coachSkill","coachNext","coachScene","coachLevel"))):
            raise ValueError("wrong attempt reference")


class PracticeMemory(Model):
    status: str
    count: int
    first: str
    transfer: str
    review: str
    hidden: bool
    reasons: list[str]
    resume: bool


def material(kind: str, data: WorkData) -> tuple[object,...]:
    if kind=="beat":
        return tuple(data.pads)
    roles,_=anchors(kind,data)
    return tuple(sorted(w.digest for w in data.waves if w.slot in roles))


def practice_memory(kind: str, versions: list[WorkVersion]) -> PracticeMemory | None:
    if not versions:
        return None
    current=versions[-1].data
    v=values(current)
    if not v.get("coachId"):
        return None
    scene=scenario(kind,v)
    done: dict[str,WorkVersion]={}
    attempts=set()
    first=""
    for row in versions:
        a=values(row.data)
        if "coachId" not in a:
            continue
        attempts.add(a["coachId"])
        if a.get("coachRef")==str(row.revision):
            first=first or row.saved
            if a["coachScene"]==scene:
                done[a["coachId"]]=row
    reasons: list[str]=[]
    seen: set[object]=set()
    independent=""
    for row in done.values():
        a=values(row.data)
        sample=material(kind,row.data)
        # Shared PCM (including swapped roles) cannot establish an independent task.
        identity=set(sample) if kind!="beat" else {sample}
        if not identity or (kind!="beat" and len(sample)!=2) or identity.intersection(seen):
            continue
        if seen and a["coachLevel"]=="Tự làm":
            independent=a["coachId"]
        seen.update(identity)
        if a["coachResult"]=="Tốt hơn":
            reasons.clear()
            continue
        roles,points=anchors(kind,row.data)
        where=" / ".join(roles+points) if roles else a["blindNote"].split(" · ",2)[1]
        reasons.append(f"Bản {row.revision} · {where} · {a['coachResult']}")
    status="Chưa đủ dữ liệu" if missing_data(kind,current) else "Nháp"
    signed=done.get(v["coachId"])
    if signed and evidence_key(kind,signed.data)!=evidence_key(kind,current):
        status="Cần kiểm lại"
    elif signed and v.get("coachRef")==str(signed.revision) and not missing_data(kind,current):
        status="Tự làm trên đề khác" if independent==v["coachId"] else (
            "Tự làm · chưa xác nhận đề khác" if v["coachLevel"]=="Tự làm" else "Hoàn thành có hỗ trợ")
    hidden=v.get("coachHide")=="yes"
    task=CASES[scene]
    return PracticeMemory(status=status,count=len(attempts),first=first,transfer=task.transfer,
        review=task.request,hidden=hidden,reasons=reasons[-2:] if len(reasons)>=2 and not hidden else [],
        resume=status in ("Nháp","Chưa đủ dữ liệu","Cần kiểm lại"))


class PracticePreview(Model):
    scene: str
    level: str
    outcome: str = ""

    def packet(self) -> Packet:
        from uuid import uuid4
        from fastapi import HTTPException
        from coach.teacher15 import Packet
        if self.scene not in CASES or self.level not in LEVELS or self.outcome not in ("",*OUTCOMES):
            raise HTTPException(422)
        task=CASES[self.scene]
        return Packet(intent="Tự nghe lại", ids=("S0",), steps=(task.check,),
            facts=(task.title,"Tự báo · "+(self.outcome or "Chưa có kết quả")),
            level=self.level,style="",goal=self.scene,revision=uuid4().hex[:20],basis="project")
