"""Bounded in-session state. Public chapters are checked again on every turn."""
from base64 import b64encode
from dataclasses import dataclass
import re
from typing import Literal, TYPE_CHECKING

if TYPE_CHECKING:
    from .mix_coach import Advice

from pydantic import Field

from coach.intent import fold
from coach.studio_task import studio_task
from coach.music_request import Action,Mode,Style,slots
from coach.practice_score import progression_pair, wav_pair
from .classroom import Model


class Composition(Model):
    key: str = Field(pattern=r"^[A-G][#b]?$")
    style: Style
    mode: Mode = "minor"
    bars: int = Field(ge=1,le=128)
    easy: bool = False
    tempo: int = Field(default=120,ge=40,le=220)


class Conversation(Model):
    composition: Composition | None = None
    subject: Literal["compose","drums","recover","trim","clear","export","other"] = "other"


@dataclass(frozen=True)
class Continuation:
    prompt: str
    plan: Composition | None = None
    listen: bool = False
    drums: bool = False
    clarify: str = ""


def continue_turn(raw: str, previous: str, state: Conversation | None, genre: str, daw: str, proposal: Action="other") -> Continuation:
    plain=" ".join(fold(raw).strip(" .!?").split())
    if daw in ("","FL Studio"):
        if previous=="choose-editor-fl" or state and state.subject=="clear":
            if re.fullmatch(r"(?:(?:con |em )?(?:o |trong |dung )?)?(?:playlist|piano ?roll)",plain):
                return Continuation("Bỏ chọn trong "+("Playlist" if "playlist" in plain else "Piano roll"))
        if previous=="choose-trim" or state and state.subject=="trim":
            if re.fullmatch(r"(?:con )?(?:not midi|midi|clip playlist|playlist|file am thanh|tep am thanh|audio)",plain):
                return Continuation("Cắt phần thừa "+plain)
        if state and state.subject=="recover" and re.fullmatch(r"(?:con )?(?:neu )?(?:la )?(?:mic|micro|microphone|thu am)",plain):
            return Continuation("Quên bấm Record khi thu micro trong FL")
        if state and state.subject=="export" and re.fullmatch(
            r"(?:khong,? )?(?:chi )?(?:xuat |render )?(?:mot |1 )?(?:ban nghe|ca bai|ban mix|file wav)",plain):
            return Continuation("Xuất WAV cả bài trong FL Studio")
        if re.fullmatch(r"(?:vay |gio )?xuat (?:rieng )?tung kenh",plain):
            return Continuation("Xuất WAV riêng từng kênh Mixer trong FL Studio")
    old=state.composition if state else None
    req=slots(raw,daw,old=bool(old and state and state.subject=='compose'),prior=old.model_dump() if old else None)
    if req.missing and req.action in ("compose","change","listen") and not re.search(r"\b(?:so chi nhip|time signature|tep nay|file nay|giay|tap tempo)\b",plain):
        return Continuation(raw,clarify=req.missing[0])
    returning=plain in {"quay lai hop am","ve lai vong hop am","quay lai vong hop am"}
    if old and state and (state.subject=="compose" or returning):
        proposed=old
        listen=False
        if returning or plain in ("tai sao lai nhu vay","ngay mai em nen hoc gi","vi sao"):
            pass
        elif plain in ("gio lam trong","lam trong","chuyen sang trong"):
            return Continuation("Dùng FPC trong FL Studio đánh pad kick",old,drums=True)
        elif req.action in ("change","listen","explain"):
            if req.action!="explain":
                proposed=Composition.model_validate({**old.model_dump(),**{
                    k:getattr(req,k) for k in req.explicit if k in {"key","mode","bars","tempo","style"}}})
            listen=req.action=="listen"
        elif proposal=="explain":
            pass
        elif proposal=="listen" and re.search(r"\b(phat|nghe|play|bat lai)\b",plain) and not re.search("khong|dung|file|tep|giay|bai|wav|mono",plain):
            listen=True
        elif plain in ("cho de danh hon","don gian hon","giai thich don gian hon","danh bang mot tay",
                       "cho em ban de hon","de choi hon","cho de hon"):
            proposed=old.model_copy(update={"easy":True})
        else:
            proposed=None
        if proposed:
            return Continuation(f"Viết vòng hợp âm {proposed.style} {proposed.bars} ô giọng {proposed.key} {proposed.mode}",proposed,listen)
    task=studio_task(raw,genre,daw)
    if task and task.action=="compose" and task.bars!=0 and (task.bars or 4)<=128:
        tempo=req.tempo or 120
        return Continuation(raw,Composition(key=task.key or "A",bars=task.bars or 4,style=task.style,tempo=tempo,mode=task.mode))
    return Continuation(raw)


def audition(plan: Composition) -> tuple[list[str],tuple[str,str],float,tuple[str,str]]:
    a,b=progression_pair(plan.key,plan.bars,plan.easy,plan.tempo,plan.mode=="major")
    first,second=wav_pair(a,b)
    return list(a.labels),(b64encode(first).decode("ascii"),b64encode(second).decode("ascii")),a.seconds,(b64encode(a.midi()).decode(),b64encode(b.midi()).decode())

def finish_turn(turn: Continuation, state: Conversation | None, result: "Advice") -> None:
    from .mix_coach import CoachClip
    sid=result.sources[0].id.partition(":")[0] if result.sources else ""
    action=studio_task(turn.prompt,daw="FL Studio")
    carry=state.composition if state else None
    if turn.plan and turn.drums and sid=="fl-fpc":
        result.conversation=Conversation(composition=turn.plan,subject="drums")
        result.summary=f"Thêm trống cho vòng {turn.plan.bars} ô"
        result.next_action="Thử kick ở phách 1 và 3, clap ở 2 và 4. "+result.next_action
    elif turn.plan and result.sources and result.sources[0].section=="The Best-Seller Progression":
        plan=turn.plan
        result.conversation=Conversation(composition=plan,subject="compose")
        if plan.easy:
            result.next_action+=" Bản dễ chơi chỉ dùng hai nốt dưới của mỗi hợp âm, bỏ nốt bậc năm."
        result.explanation+=f" Thử nhịp 4/4 ở {plan.tempo} BPM."
        span=min(plan.bars,16,32*plan.tempo//240)
        result.mix_prompt="Ví dụ hòa âm chung, A/B chỉ so độ ngân. Nghe khoảng nghỉ trước mỗi lần chuyển hợp âm. A ngân dài, B ngắt sớm hơn."
        if span!=plan.bars:
            result.limitations.append(f"Mẫu trích {span} ô đầu trong {plan.bars} ô, giới hạn 16 ô và 32 giây.")
        if turn.listen:
            labels,waves,duration,files=audition(plan.model_copy(update={"bars":span}))
            result.clips=[CoachClip(name=name,wav=wave,harmony=labels,midi=midi)
                          for name,wave,midi in zip(("A · Ngân dài","B · Ngắt sớm"),waves,files,strict=True)]
            result.demo_seconds=duration
            result.mode="Minh họa trên máy"
            result.limitations.append("Âm tổng hợp cùng mức RMS. Nốt ngắn có thể nghe nổi hơn.")
    elif turn.plan:
        result.conversation=None
    elif sid=="fl-score-log":
        result.conversation=Conversation(composition=carry,subject="recover")
    elif sid in {"fl-render","fl-export","fl-midi-export"}:
        result.conversation=Conversation(composition=carry,subject="export")
    elif action and sid and action.action.startswith(("clear-","trim-")):
        result.conversation=Conversation(composition=carry,subject="trim" if action.action.startswith("trim-") else "clear")
    elif carry:
        result.conversation=Conversation(composition=carry)
    if turn.plan:
        for claim in result.claims:
            if claim.kind=="explanation":
                claim.text=result.explanation
        if len(result.claims)>=2 and result.scope=="knowledge":
            result.claims[0].text=result.summary
            result.claims[1].text=result.next_action
