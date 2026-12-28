"""Resolve explicit channel edits and ellipsis without retaining free text."""
from pathlib import Path
import re
import sqlite3
from coach import knowledge as kb
from coach.clauses14 import advice_only, correction, normalized, parse
from coach.procedures13 import rows_for
from .mix_coach import Advice, Question, clarify
from .turn36 import Conversation, DrumMove

CHANNELS={"kick":"kick","clap":"clap","snare":"snare","hi hat":"hi-hat","hat":"hi-hat"}


def coach_drums(q: Question, root: Path) -> Advice | None:
    from .coaching import source
    state=q.conversation
    previous=state.drum_moves if state else []
    words=normalized(q.question).strip(" ?!.")
    parts=parse(correction(q.question))
    moves=[]
    check=False
    if previous and re.fullmatch(r"(?:lam )?(?:giong (?:vay|the)|tuong tu|nhu cu)(?: nhung)? cho (kick|hi hat|snare|clap|hat)",words):
        target=next(v for k,v in CHANNELS.items() if words.endswith(" "+k))
        moves=[previous[-1].model_copy(update={"target":target})]
    elif previous and re.fullmatch(r"(?:(?:con|vay) )?(?:cai sau|y sau|cai thu hai|cai truoc|cai dau)",words):
        moves=[previous[0 if words.endswith(("truoc","dau")) else -1]]
    elif previous and re.search(r"^(?:vay |em |minh )?(?:lam tiep|chua hieu|van chua|lam roi|khong duoc|nghe khong)",words):
        moves=previous
        check=True
    elif (parts and all(p.field=="force" or p.operation!="edit" for p in parts)
          and not advice_only(q.question) and not re.search(r"\b(?:fpc|pad|swing|quantize|scale levels|pitch|gain|mixer|bai moi|plugin)\b",words)):
        for p in parts:
            if p.field!="force" or p.operation!="edit":
                continue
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
    if check:
        names=" và ".join(m.target for m in moves)
        steps=[f"Solo {names}. Cho phát lặp một ô rồi so nốt đã chỉnh với nốt gốc ở cùng mức nghe. Cột Velocity có đổi mà âm thanh vẫn như cũ không?"]
    answer=Advice(scope="knowledge",summary="Kiểm phản ứng của nhạc cụ" if check else "Chỉnh lực đánh riêng từng kênh trên bản sao",
        next_action=" ".join(steps),explanation="Velocity là lực đánh từng nốt. Chỉ thay các cột đã chọn, giữ vị trí, độ dài và tempo.",
        verify="Nghe riêng từng kênh rồi mở cả nhịp. So các cột đã chỉnh với bản gốc, hoàn tác nếu mất điểm nhấn.",
        limitations=["Nhạc cụ có thể không phản ứng với velocity. Chưa nghe bản thu."],
        sources=[ref],index_version=version,topic=kb.reference("fl-velocity",ref.section),
        conversation=(state or Conversation()).model_copy(update={"drum_moves":moves}))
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
