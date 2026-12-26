"""Attach verified sources to PC lessons without changing grade or composition."""
from pathlib import Path
import os
import sqlite3

from coach import graph12 as g, knowledge as kb
from .mix_coach import Advice, Question

ERRORS=(OSError, sqlite3.Error, ValueError, KeyError, TypeError)


def enabled() -> bool:
    return os.getenv("DAW_GRAPH12")=="1" or os.getenv("DAW_AGENT12")=="1"


def clear(a: Advice) -> None:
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


def attach(q: Question, a: Advice, root: Path) -> None:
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
    if not g.topics(q.question,q.daw):
        return
    try:
        result=g.search(q.question,root,q.daw)
        if not result.rows or len(result.rows)<min(4,len(result.intents)):
            clear(a)
            return
        a.graph_generation=result.graph
        a.index_version=result.generation
        a.sources=[source(row) for row in result.rows]
        if a.observations:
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
        if q.level=="deep":
            a.explanation+=" "+str(g.lessons()[guide.lesson]["exercise"])[:240]
    except ERRORS:
        clear(a)


def verify(root: Path, a: Advice) -> None:
    from .coaching import source
    if not a.graph_generation:
        return
    ids=tuple(s.id.partition(":")[0] for s in a.sources)
    rows=g.checked(root,a.index_version,a.graph_generation,ids)
    if not rows or [source(r) for r in rows]!=a.sources:
        raise ValueError("source changed")
