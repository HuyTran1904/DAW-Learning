"""Attach verified sources to PC lessons without changing grade or composition."""
from pathlib import Path
from typing import Callable
from coach import agent12
from coach.intent import fold
import re
from coach.evidence12 import MetricPair
import os
import sqlite3

from coach import graph12 as g, knowledge as kb
from .mix_coach import Advice, Question

ERRORS=(OSError, sqlite3.Error, ValueError, KeyError, TypeError)


def enabled() -> bool:
    return os.getenv("DAW_GRAPH12")=="1" or os.getenv("DAW_AGENT12")=="1"


def clear(a: Advice) -> None:
    a.trace12=[]
    a.sources=[]
    a.claims=[]
    a.lesson11=None
    a.index_version=a.graph_generation=""
    a.scope="missing"
    a.summary="Chưa đủ căn cứ để hướng dẫn bước này."
    a.explanation=a.practice=a.reflection=a.topic=a.review_topic=""
    a.lesson_id=None
    a.limitations=["Chưa xác minh được nguồn phù hợp với yêu cầu."]
    a.next_action="Bạn đang thử thao tác nào trong FL Studio?"
    a.verify="Giữ bản gốc và chỉ thay một yếu tố trên bản sao."
    a.missing_inputs=[a.next_action]


def paired(a: Advice, revision: str) -> MetricPair|None:
    for left in a.observations:
        if not left.id.startswith("A.") or left.value is None:
            continue
        for right in a.observations:
            if (right.id=="B."+left.id[2:] and right.value is not None and right.unit==left.unit
                    and (right.start,right.end)==(left.start,left.end)):
                return MetricPair(id=left.id,finding=left.metric,region=f"{left.start}–{left.end} s",
                        revision=revision,criterion="so cùng đoạn",unit=left.unit,a=left.value,b=right.value)
    return None


def attach(q: Question, a: Advice, root: Path, cancelled: Callable[[],bool]|None=None) -> None:
    from .coaching import source
    if (q.context!="studio" or q.local or a.routing=="restricted" or a.first_song
            or a.conversation and a.conversation.composition or q.conversation and q.conversation.composition
            or q.daw not in ("","FL Studio")):
        return
    if reason:=g.mismatch(q.question):
        clear(a)
        a.summary=reason
        return
    if a.clips and not a.observations or g.restricted(q.question,q.daw):
        return
    names=g.topics(q.question,q.daw)
    if not names:
        return
    try:
        if not enabled():
            # A single, explicit FL operation can go straight to its approved chapter.
            # Keep the richer composition, practice, multi-topic and audio flows intact.
            if len(names)!=1 or a.observations or a.first_song or a.choices or q.previous and q.question=="ôn kiến thức":
                return
            name=names[0]
            cues={
                "jazz":r"maj7|cmaj7|bay truong",
                "swing":r"swing|nhun|shuffle|swingmix",
                "grid":r"dau (?:tung )?(?:not|note)|onset|vi tri not|moc vao",
                "clone":r"clone|arrangements?|ban sao playlist",
            }
            if name not in cues or not re.search(r"\b(?:"+cues[name]+r")\b",fold(q.question)):
                return
            sid=g.ROUTES[name].sid
            version,rows=kb.lookup((sid,),root)
            if len(rows)!=1 or not g.safe_note(rows[0]):
                clear(a)
                return
            result=g.Result(version,"",names,[sid],[sid],rows,{})
        elif agent12.on():
            revision=kb.digest([r.model_dump() for r in a.observations])[:20]
            state=agent12.resolve(q.question,root,graph=os.getenv("DAW_GRAPH12")=="1",
                daw=q.daw,revision=revision,finding=paired(a,revision),cancelled=cancelled,
                current=lambda:kb.digest([r.model_dump() for r in a.observations])[:20])
            a.trace12=state.trace
            result=state.result
        else:
            result=g.search(q.question,root,q.daw)
        if not result.rows or len(result.rows)<min(4,len(result.intents)):
            clear(a)
            return
        a.graph_generation=result.graph
        a.index_version=result.generation
        a.sources=[source(row) for row in result.rows]
        if a.observations:
            if "low" in result.intents:
                a.limitations.append("Các số đo chỉ thuộc đoạn đã chọn. Chưa tách được kick và bass để xác nhận che lấp.")
            return
        primary=result.rows[0]
        guides=[g.ROUTES[n] for n in result.intents[:len(result.rows)]]
        guide=guides[0]
        if a.conversation and a.conversation.pending and {"vocal","low","hook"}<=set(result.intents):
            return
        a.summary=guide.hypothesis
        if len(guides)>1:
            a.summary+=" "+" ".join(r.hypothesis for r in guides[1:])
        a.explanation=guide.when+". "+guide.exception
        a.next_action=primary["note"]
        if guide.sid=="fl-arrange-clone":
            a.summary="Clone trong Playlist tạo bản sao bố cục để thử thứ tự đoạn khác."
        if guide.sid=="fl-swing-mix":
            a.next_action="Trong Channel Rack, chọn kênh cần giữ thẳng, dùng Set swingmix for selected để giảm đáp ứng với Global Swing."
        if guide.sid=="trap-potila":
            a.next_action="Trong Mixer, giữ kick cố định và giảm nhẹ bass trên bản sao."
        if guide.sid=="fl-peq2":
            a.next_action="Trên Insert của nhạc cụ, mở Fruity Parametric EQ 2 và hạ nhẹ một vùng."
        a.verify=guide.check+" Nếu chưa rõ lợi ích, giữ bản cũ."
        a.topic=kb.reference(primary["id"],primary["section"])
        a.review_topic=a.practice=a.reflection=""
        a.scope="knowledge"
        a.lesson_id=None
        a.choices=[]
        a.claims=[]
        a.missing_inputs=[]
        a.limitations=["Chưa đo bản thu. "+r.exception for r in guides]
        if q.level=="deep" and enabled():
            a.explanation+=" "+str(g.lessons()[guide.lesson]["exercise"])[:240]
    except ERRORS:
        clear(a)


def verify(root: Path, a: Advice) -> None:
    from .coaching import source
    if not a.graph_generation and not a.trace12:
        return
    ids=tuple(s.id.partition(":")[0] for s in a.sources)
    rows=g.checked(root,a.index_version,a.graph_generation,ids)
    if not rows or [source(r) for r in rows]!=a.sources:
        raise ValueError("source changed")
