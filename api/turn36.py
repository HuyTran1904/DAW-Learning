"""Bounded in-session state. Public chapters are checked again on every turn."""
from base64 import b64encode
from dataclasses import dataclass
from hashlib import sha256
import re
from secrets import token_hex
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


class DrumMove(Model):
    target: Literal["kick","snare","clap","hi-hat"]
    direction: Literal[-1,1]
    ramp: bool = False


def drum_follow(raw:str) -> Literal["second","masked"] | None:
    """Only classify a listening report. New edits and cancellations start a turn."""
    from coach.clauses14 import normalized
    words=normalized(raw).strip(".?! ")
    if re.fullmatch(r"(?:(?:con|voi) )?(?:cai sau|cai thu hai|y sau)[ ,]+"
                    r"(?:(?:em|minh|toi|van) )*(?:chua|khong) nghe(?: ra| ro)?(?: nhe| a)?",words):
        return "second"
    if re.fullmatch(r"(?:(?:em|minh|toi|da|vua) )*(?:solo|nghe rieng)(?: roi)?[ ,]+"
                    r"(?:(?:ma|nhung|khi|luc|nghe|chung|lai|van|bi|ca|nhip) )*"
                    r"(?:chim|khong ro|che|khong nghe(?: ra)?)(?: nua| a)?",words):
        return "masked"
    return None


class Conversation(Model):
    drum_moves: list[DrumMove] = Field(default_factory=list,max_length=4)
    pending: list[Literal["vocal","bass","section","timing"]] = Field(default_factory=list,max_length=4)
    focus: int = Field(default=0,ge=0,le=3)
    revision: str = Field(default="",pattern=r"^(?:[a-f0-9]{20})?$")
    undo: Composition | None = None
    composition: Composition | None = None
    subject: Literal["compose","drums","recover","trim","clear","export","duck_alt","tone","other"] = "other"


@dataclass(frozen=True)
class Continuation:
    prompt: str
    plan: Composition | None = None
    listen: bool = False
    drums: bool = False
    clarify: str = ""
    intent: str = ""
    comparison: int|None = None
    focus: int = 0
    solo: bool = False
    preview: bool = False

    def advance(self,state: Conversation|None) -> Conversation:
        if not self.plan:
            raise ValueError("no composition")
        if state and state.subject=="compose" and state.composition==self.plan and self.intent!="create":
            return state
        prior=state.composition if state and self.intent not in ("create","undo") else None
        # Identical musical content in two tabs must not authorize cross-session previews.
        parent=state.revision if state and self.intent!="create" else token_hex(16)
        revision=sha256((parent+self.plan.model_dump_json()).encode()).hexdigest()[:20]
        return Conversation(subject="compose",composition=self.plan,undo=prior,revision=revision)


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
    if re.fullmatch(r"(?:hoan tac(?: thay doi(?: vua roi)?| phan vua sua)?|undo|quay lai ban truoc)",plain):
        if not state or not state.undo or state.subject!="compose":
            return Continuation(raw,clarify="undo")
        before=state.undo
        return Continuation(f"Viết vòng hợp âm {before.style} {before.bars} ô giọng {before.key} {before.mode}",before,intent="undo")
    if old and state and state.subject=="compose":
        if re.fullmatch(r"(?:cho (?:minh )?)?nghe rieng",plain):
            if not state.focus:
                return Continuation(raw,clarify="style")
            plain=f"nghe cach phoi {state.focus} rieng"
        sample=re.fullmatch(r"nghe cach phoi(?: ([123]))?( rieng)?",plain)
        if sample:
            if not old.style or old.bars<2:
                return Continuation(raw,clarify="style")
            return Continuation(f"Viết vòng hợp âm {old.style} {old.bars} ô giọng {old.key} {old.mode}",
                                old,True,intent="listen",focus=int(sample[1] or 1),solo=bool(sample[2]))
    stop=bool(re.fullmatch(r"(?:dung phat|dung nghe|stop|ngung phat|tat tieng mau)",plain))
    req=slots(raw,daw,old=bool(old and state and state.subject=='compose'),prior=old.model_dump() if old else None)
    if req.missing and req.action in ("compose","change","listen") and not re.search(r"\b(?:so chi nhip|time signature|tep nay|file nay|giay|tap tempo)\b",plain):
        return Continuation(raw,clarify=req.missing[0])
    returning=plain in {"quay lai hop am","ve lai vong hop am","quay lai vong hop am"}
    if old and state and (state.subject=="compose" or returning):
        proposed=old
        listen=False
        if stop or returning or plain in ("tai sao lai nhu vay","ngay mai em nen hoc gi","vi sao","van giu cai truoc","giu cai truoc","giu ban hien tai"):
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
            return Continuation(f"Viết vòng hợp âm {proposed.style} {proposed.bars} ô giọng {proposed.key} {proposed.mode}",proposed,listen,intent="stop" if stop else req.action,
                                comparison=req.tempo if req.action=="explain" else None,preview=req.preview)
    task=studio_task(raw,genre,daw)
    if task and task.action=="compose" and task.bars!=0 and (task.bars or 4)<=128:
        tempo=req.tempo or 120
        return Continuation(raw,Composition(key=task.key or "A",bars=task.bars or 4,style=task.style,tempo=tempo,mode=task.mode),intent="create")
    return Continuation(raw)


def preview_id(turn: Continuation, state: Conversation | None) -> str:
    if not state or not turn.preview or not turn.plan or not turn.listen or turn.clarify:
        return ""
    return sha256(("preview:"+state.model_dump_json()+turn.plan.model_dump_json()).encode()).hexdigest()[:20]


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
        audition_state=turn.advance(state)
        result.keep_playing=turn.intent=="explain" and carry==plan
        if turn.preview:
            audition_state=audition_state.model_copy(update={"revision":preview_id(turn,state)})
        result.conversation=state if turn.preview else audition_state
        if turn.focus:
            result.conversation=audition_state.model_copy(update={"focus":turn.focus})
        if turn.preview:
            result.preview_revision=audition_state.revision
            result.summary=f"Nghe tạm {plan.tempo} BPM · Chưa lưu. "+result.summary
        if turn.intent=="undo":
            result.summary="Đã hoàn tác · "+result.summary
        elif turn.intent=="stop":
            result.summary="Đã dừng nghe · "+result.summary
        if carry and not turn.preview and turn.intent!="create" and carry!=plan:
            change=[]
            if (carry.key,carry.mode)!=(plan.key,plan.mode):
                def key_name(c:Composition)->str:
                    return c.key+(" thứ" if c.mode=="minor" else " trưởng")
                change.append(f"{key_name(carry)} → {key_name(plan)}")
            for field,unit in (("style",""),("bars"," ô"),("tempo"," BPM")):
                x,y=getattr(carry,field),getattr(plan,field)
                if x!=y:
                    change.append(f"{x} → {y}{unit}")
            if carry.tempo==plan.tempo and change:
                change.append(f"giữ {plan.tempo} BPM")
            if change:
                result.next_action=" · ".join(change)+". "+result.next_action
        if turn.comparison:
            reference=turn.comparison
            result.explanation+=(
                f" Ở {reference} BPM, một phách dài {60000/reference:.1f} ms, so với {60000/plan.tempo:.1f} ms ở vòng hiện tại."
                " Thử bật metronome trên bản sao và gõ cùng một hình tiết tấu. Mật độ nốt cũng ảnh hưởng cảm giác gấp."
            )
        if plan.easy:
            result.next_action+=" Bản dễ chơi chỉ dùng hai nốt dưới của mỗi hợp âm, bỏ nốt bậc năm."
        result.explanation+=f" Thử nhịp 4/4 ở {plan.tempo} BPM."
        span=min(plan.bars,16,32*plan.tempo//240)
        result.mix_prompt="Ví dụ hòa âm chung, A/B chỉ so độ ngân. Nghe khoảng nghỉ trước mỗi lần chuyển hợp âm. A ngân dài, B ngắt sớm hơn."
        if span!=plan.bars:
            result.limitations.append(f"Mẫu trích {span} ô đầu trong {plan.bars} ô, giới hạn 16 ô và 32 giây.")
        if turn.focus:
            from coach.style66 import pair,encode,listening,validate_pair
            scores=pair(plan.style,turn.focus,plan.key,plan.mode=="major",plan.tempo,span,turn.solo)
            if not validate_pair(*scores,plan.style,turn.focus):
                result.limitations.append("Chưa có khác biệt rõ ở cách xếp này. Thử bài khác hoặc tăng số ô.")
                return
            result.style_focus=turn.focus
            result.style_solo=turn.solo
            result.clips=[CoachClip(name=name,revision=audition_state.revision,
                                    wav=b64encode(wave).decode(),harmony=list(score.labels),
                                    midi=b64encode(score.midi()).decode())
                          for name,score,wave in zip(("A · Gốc","B · Biến thể"),scores,encode(*scores),strict=True)]
            result.demo_seconds=scores[0].seconds
            result.mode="Bài phối nguyên tác · "+plan.style
            result.mix_prompt,result.next_action=listening(*scores,plan.style,turn.focus)
            result.next_action+=" Mốc thời gian tính theo 480 tick mỗi phách."
            result.explanation=f"Cùng hòa âm 4/4, {plan.tempo} BPM. "+("Chỉ nghe lớp cần so." if turn.solo else "Giữ nguyên nền để so.")
            if plan.style in {"Modern Pop","Pop Ballad"}:
                result.explanation+=" Thử với V-Pop, C-Pop hoặc K-Pop rồi hát thử xem phần đệm có che lời không."
            elif plan.style!="Trap":
                result.explanation+=" Thử trong Alternative R&B hoặc Pop R&B, giữ lại nếu hợp với quãng giọng hát."
            else:
                result.explanation+=" Thử trong melodic trap, bỏ bớt hi-hat nếu nghe lấn giai điệu."
            result.verify="Nhân đôi pattern trong FL Studio, chỉ sửa một yếu tố rồi chuyển A/B ở cùng mức."
            result.limitations.append("Đây là một cách thử, không phải quy tắc thể loại. Đã cân năng lượng có trọng số K, cảm nhận vẫn tùy âm sắc.")
        elif turn.listen:
            labels,waves,duration,files=audition(plan.model_copy(update={"bars":span}))
            result.clips=[CoachClip(revision=audition_state.revision,name=name,wav=wave,harmony=labels,midi=midi)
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
