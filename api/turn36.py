"""Bounded in-session state. Public chapters are checked again on every turn."""
from base64 import b64encode
from dataclasses import dataclass
import re
from typing import Literal, TYPE_CHECKING

if TYPE_CHECKING:
    from .mix_coach import Advice

from pydantic import Field

from coach.intent import fold
from coach.studio_task import bar_count, studio_task
from coach.practice_score import progression_pair, wav_pair
from .classroom import Model


class Composition(Model):
    key: str = Field(pattern=r"^[A-G][#b]?$")
    style: Literal["R&B","Pop R&B","Neo-Soul",""]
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


def continue_turn(raw: str, previous: str, state: Conversation | None, genre: str, daw: str) -> Continuation:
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
    returning=plain in {"quay lai hop am","ve lai vong hop am","quay lai vong hop am"}
    if old and state and (state.subject=="compose" or returning):
        change=bar_count(plain)
        proposed=old
        listen=False
        if returning or plain in ("tai sao lai nhu vay","ngay mai em nen hoc gi","vi sao"):
            pass
        elif plain in ("gio lam trong","lam trong","chuyen sang trong"):
            return Continuation("Dùng FPC trong FL Studio đánh pad kick",old,drums=True)
        elif plain in ("thu nghe","nghe thu","nghe vi du a/b","phat thu","cho em nghe"):
            listen=True
        elif plain in ("cho de danh hon","don gian hon","giai thich don gian hon","danh bang mot tay",
                       "cho em ban de hon","de choi hon","cho de hon"):
            proposed=old.model_copy(update={"easy":True})
        elif change and 1<=change<=128 and re.fullmatch(r"(?:doi|tang|giam|chuyen)(?: thanh| sang| len| con)? \d+ (?:o(?: nhip)?|bars?)",plain):
            proposed=old.model_copy(update={"bars":change})
        elif re.fullmatch(r"(?:khong,? )?(?:doi|chuyen) sang (?:giong )?(?:do|re|mi|fa|sol|la|si|[a-g]) (?:thu|minor)",plain):
            changed=studio_task("Viết vòng hợp âm R&B "+raw)
            if not changed or not changed.key:
                return Continuation(raw)
            proposed=old.model_copy(update={"key":changed.key})
        elif (speed:=re.fullmatch(r"(?:doi (?:sang )?)?(\d{2,3}) bpm",plain)) and 40<=int(speed[1])<=220:
            proposed=old.model_copy(update={"tempo":int(speed[1])})
        else:
            proposed=None
        if proposed:
            return Continuation(f"Viết vòng hợp âm {proposed.style} {proposed.bars} ô giọng {proposed.key} minor",proposed,listen)
    task=studio_task(raw,genre,daw)
    if task and task.action=="compose" and task.bars!=0 and (task.bars or 4)<=128:
        bpm=re.search(r"\b(\d{2,3}) bpm\b",plain)
        tempo=int(bpm[1]) if bpm and 40<=int(bpm[1])<=220 else 120
        return Continuation(raw,Composition(key=task.key or "A",bars=task.bars or 4,style=task.style,tempo=tempo))
    return Continuation(raw)


def audition(plan: Composition) -> tuple[list[str],tuple[str,str],float]:
    a,b=progression_pair(plan.key,plan.bars,plan.easy,plan.tempo)
    first,second=wav_pair(a,b)
    return list(a.labels),(b64encode(first).decode("ascii"),b64encode(second).decode("ascii")),a.seconds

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
        if plan.bars<=16 and plan.bars*240<=32*plan.tempo:
            result.mix_prompt="Nghe khoảng nghỉ trước mỗi lần chuyển hợp âm. A ngân dài, B ngắt sớm hơn."
            if turn.listen:
                labels,waves,duration=audition(plan)
                result.clips=[CoachClip(name=name,wav=wave,harmony=labels)
                              for name,wave in zip(("A · Ngân dài","B · Ngắt sớm"),waves,strict=True)]
                result.demo_seconds=duration
                result.mode="Minh họa trên máy"
                result.limitations.append("Âm tổng hợp cùng mức RMS. Nốt ngắn có thể nghe nổi hơn.")
        else:
            result.mix_prompt=""
            result.limitations.append("Để nghe mẫu, chọn tối đa 16 ô và 32 giây. Thử đổi sang 4 ô.")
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
