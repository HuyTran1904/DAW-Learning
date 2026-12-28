"""Resolve explicit channel edits and ellipsis without retaining free text."""
from pathlib import Path
import re
import sqlite3
from coach import knowledge as kb
from coach.clauses14 import advice_only, normalized
from coach.procedures13 import rows_for
from .mix_coach import Advice, Question, clarify
from .turn36 import Conversation, DrumMove

CHANNELS={"kick":"kick","clap":"clap","snare":"snare","hi hat":"hi-hat","hat":"hi-hat"}


def coach_drums(q: Question, root: Path) -> Advice | None:
    from .coaching import source
    state=q.conversation
    previous=state.drum_moves if state else []
    words=normalized(q.question).strip(" ?!.")
    parts=q.clauses()
    lengths=[p for p in parts if p.field=="length" and p.operation=="edit"]
    if any(p.target=="notes" and re.search(r"\bno\b",normalized(p.raw)) for p in lengths):
        # A recorded clip can be audio or MIDI. Keep the media choice and
        # never treat a pronoun in a different clause as a drum reference.
        from coach.studio_task import studio_task
        task=studio_task(q.question,q.genre,q.daw)
        if task and task.action in ("choose-trim","trim-audio","trim-clip","trim-note"):
            return None
        return clarify("Chưa rõ nốt cần đổi độ dài.","Bạn muốn sửa đuôi nốt trên kênh nào?")
    if any(p.target in CHANNELS and (p.certainty=="ambiguous" or any(
            other.field=="length" and (other.target=="notes" or CHANNELS.get(other.target)==CHANNELS[p.target])
            and (other.preserve or other.direction!=p.direction) for other in parts)) for p in lengths):
        a=clarify("Hai yêu cầu về đuôi nốt chưa khớp.","Bạn muốn giữ, kéo dài hay rút ngắn nốt nào?")
        a.conversation=state
        return a
    if (len(lengths)==1 and lengths[0].target in CHANNELS and lengths[0].direction and
            not advice_only(q.question)
            and all(p.field=="length" or p.preserve for p in parts)):
        from .windows14 import Guide,ground
        target=CHANNELS[lengths[0].target]
        direction="phải" if lengths[0].direction>0 else "trái"
        return ground(Guide("edit",f"Chỉ đổi độ dài nốt {target}",
            f"Trên bản sao, mở Piano roll của {target}. Dùng Draw kéo mép phải nốt sang {direction}, giữ đầu nốt và velocity.",
            "Độ dài ô nốt quyết định lúc nhả phím. Mẫu phát trọn một lần (one-shot) có thể vẫn vang hết.",
            "So cùng một nốt trước và sau ở cùng mức. Nếu đuôi âm không đổi, kiểm tra nhạc cụ có ngắt tiếng khi nhả phím không."),q,root)
    moves=[]
    check=False
    masked=bool(re.search(r"\b(?:da |vua )?(?:solo|nghe rieng)\b",words) and
                re.search(r"\b(?:chim|khong ro|bi che|khong nghe)\b",words))
    if masked and not previous:
        return clarify("Chưa xác định được tiếng vừa nghe riêng.","Bạn vừa solo kênh nào?")
    if masked and previous and len(previous)!=1:
        return clarify("Cần xác định tiếng bị chìm.","Bạn vừa nghe riêng kênh nào?")
    if not state and re.search(r"\b(?:cai sau|cai truoc|cai dau|cai thu hai)\b",words):
        return clarify("Chưa xác định được kênh trước.","Bạn đang nói về kênh nào?")
    if masked and previous:
        moves=previous
        check=True
    elif previous and re.fullmatch(r"(?:lam )?(?:giong (?:vay|the)|tuong tu|nhu cu)(?: nhung)? cho (kick|hi hat|snare|clap|hat)",words):
        target=next(v for k,v in CHANNELS.items() if words.endswith(" "+k))
        moves=[previous[-1].model_copy(update={"target":target})]
    elif previous and re.fullmatch(r"(?:(?:con|vay) )?(?:cai sau|y sau|cai thu hai|cai truoc|cai dau)",words):
        moves=[previous[0 if words.endswith(("truoc","dau")) else -1]]
    elif previous and re.search(r"\b(?:cai sau|cai thu hai)\b",words) and re.search(r"chua nghe|khong nghe",words):
        moves=[previous[-1]]
        check=True
    elif previous and re.search(r"^(?:vay |em |minh )?(?:lam tiep|chua hieu|van chua|lam roi|khong duoc|nghe khong)",words):
        moves=previous
        check=True
    elif (parts and all(p.field=="force" or p.operation!="edit" for p in parts)
          and not advice_only(q.question) and not re.search(r"\b(?:fpc|pad|compressor|may nen|swing|quantize|scale levels|pitch|gain|mixer|bai moi|plugin)\b",words)):
        for p in parts:
            if p.field!="force" or p.operation!="edit":
                continue
            if p.certainty=="ambiguous":
                return clarify("Hai hướng điều chỉnh chưa khớp.","Bạn muốn tăng hay giảm lực đánh?")
            if p.target=="notes" and (any(c.target in CHANNELS for c in parts) or
                    re.search(r"\b(?:cho no|cua no|kenh do|kenh kia)\b",words)):
                if len(previous)==1 and p.direction:
                    moves.append(DrumMove(target=previous[0].target,direction=p.direction,ramp=p.scope=="ramp"))
                    continue
                return clarify("Chưa rõ đích của từng hướng.","Bạn muốn chỉnh lực trên kênh nào?")
            if p.target in CHANNELS and not p.direction and any(c.direction for c in parts if c.field=="force"):
                return clarify("Thiếu hướng cho một kênh.",f"Bạn muốn tăng, giảm hay giữ lực {CHANNELS[p.target]}?")
            if p.target not in CHANNELS or not p.direction:
                return None
            moves.append(DrumMove(target=CHANNELS[p.target],direction=p.direction,ramp=p.scope=="ramp"))
        if any(x.target==y.target and x.direction!=y.direction for x in moves for y in moves) or any(
            CHANNELS.get(p.target)==x.target for p in parts if p.field=="force" and p.preserve for x in moves):
            a=clarify("Hai hướng trên cùng một kênh chưa khớp.","Bạn muốn giữ, tăng hay giảm lực của kênh đó?")
            a.conversation=state
            return a
    if not moves or len(moves)>4:
        return None
    try:
        version,rows=rows_for(["fl-velocity"],root)
        if version!=kb.active(root) or "fl-velocity" in kb.revoked(root) or not rows:
            raise ValueError()
        ref=source(rows[0])
    except (ValueError,KeyError,TypeError,sqlite3.Error,OSError):
        return clarify("Thiếu nguồn kiểm tra lực nốt.","Bạn có thể mở Help của Channel Rack không?")
    steps=[]
    for m in moves:
        level="cao" if m.direction>0 else "thấp"
        change=" dần theo thứ tự nốt" if m.ramp else " hơn cùng một lượng"
        steps.append(f"Trong Channel Rack, chọn kênh {m.target}, mở Graph Editor → Velocity. Kéo các cột lực {level}{change}.")
    held=list(dict.fromkeys(CHANNELS[p.target] for p in parts if p.preserve and p.target in CHANNELS))
    if held:
        steps.append("Giữ nguyên kênh "+" và ".join(held)+".")
    if any(p.field=="tempo" and p.preserve for p in parts):
        steps.append("Giữ nguyên tempo.")
    if any(p.field=="grid" and p.preserve for p in parts):
        steps.append("Giữ tempo và vị trí nốt trên lưới.")
    if check:
        names=" và ".join(m.target for m in moves)
        steps=[f"Solo {names}. Cho phát lặp một ô rồi so nốt đã chỉnh với nốt gốc ở cùng mức nghe. Cột Velocity có đổi mà âm thanh vẫn như cũ không?"]
    if masked and check:
        steps=[f"Giữ cả nhịp, chỉ thay lực {moves[0].target} trên bản sao. Gõ tay theo điểm vào khi đảo A và B ở cùng mức nghe."]
    answer=Advice(scope="knowledge",summary="Kiểm phản ứng của nhạc cụ" if check else "Chỉnh lực đánh riêng từng kênh trên bản sao",
        next_action=" ".join(steps),explanation="Velocity là lực đánh từng nốt. Chỉ thay các cột đã chọn, giữ vị trí, độ dài và tempo.",
        verify="Nghe riêng từng kênh rồi mở cả nhịp. So các cột đã chỉnh với bản gốc, hoàn tác nếu mất điểm nhấn.",
        limitations=["Nhạc cụ có thể không phản ứng với velocity. Chưa nghe bản thu."],
        sources=[ref],index_version=version,topic=kb.reference("fl-velocity",ref.section),
        conversation=(state or Conversation()).model_copy(update={"drum_moves":moves}))
    if masked and check:
        answer.verify="Nếu vẫn chìm, so lại cột lực cùng một nốt và kiểm nhạc cụ có phản ứng với velocity không. Giữ bản gốc nếu mất độ nhún."
    # The narrower channel action must retain the checked graph chapter and
    # the Agent verification. Never show a step rejected by the final gate.
    from .retrieval12 import attach,enabled
    from coach.tasks13 import operations
    if enabled() and not check and len(moves)==1 and tuple(operations(q.question))==("force",):
        route=answer.model_copy(deep=True)
        attach(q,route,root)
        if route.scope=="missing" or not route.sources:
            return route
        if route.sources[0].id!=ref.id:
            return clarify("Cần kiểm lại nguồn về lực đánh.","Bạn đang chỉnh lực của kênh nào?")
        answer.trace12=route.trace12
        answer.practice13=route.practice13
        answer.graph_generation=route.graph_generation
    return answer
