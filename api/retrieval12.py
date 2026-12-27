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


def boundary(q: Question, root: Path) -> Advice|None:
    """Check the request before an older retriever can supply unrelated evidence."""
    from .mix_coach import clarify
    if q.context!="studio" or not q.guided:
        return None
    issue=g.scope_issue(q.question,q.daw)
    if not issue:
        return None
    if issue=="workstation" and (not enabled() or q.editor_choice):
        return None
    if issue=="workstation" and not g.scope_issue(q.question,""):
        # The FL graph is inapplicable, but the local library may already have
        # a specific, verified procedure for the explicitly requested editor.
        try:
            _,hits=kb.search(q.question,root,daw=q.daw)
            if hits:
                row=hits[0]
                editor=row.get("daw","")
                signals=set(row.get("reason",()))-{"ableton","live","audacity"}
                if (editor in ("Ableton Live","Audacity") and fold(editor.split()[0]) in fold(q.question)
                        and (len(signals)>=2 or "exercise" in signals) and g.safe_note(row)):
                    return None
        except ERRORS:
            pass
    if issue=="taste" and not enabled():
        return None
    if issue=="evidence" and not enabled() and not re.search(r"\b(midi|note|tick)\b",fold(q.question)):
        return None
    reason,action,check={
        "permission":("Coach không đọc thông tin bí mật hoặc tự cộng điểm.",
                      "Hãy mô tả thao tác âm nhạc bạn muốn thử.","Kiểm tra tiến độ trong Hồ sơ."),
        "blind":("Hãy hoàn thành lượt tự kiểm trước khi xem giải thích.",
                 "Nghe lại cùng đoạn và tự chọn câu trả lời.","Mở phản hồi sau khi nộp."),
        "workstation":("Bạn đang chọn FL Studio nhưng câu hỏi nhắc đến phần mềm khác.",
                       "Bạn muốn làm bước này trong DAW nào?","Đối chiếu tên và phiên bản phần mềm trước khi thao tác."),
        "quality":("Một dấu hiệu riêng lẻ chưa đủ để kết luận chất lượng, thể loại hay năng lực.",
                   "Chọn một mục tiêu nghe cụ thể rồi so hai phương án ở cùng mức.",
                   "Thử lại trên đoạn mới và ghi điều vẫn nghe thấy sau khi đảo thứ tự."),
        "unmeasured":("Chưa có dữ liệu phù hợp để xác nhận số đo này.",
                   "Kiểm nốt bằng MIDI, âm thanh bằng WAV và từng nhạc cụ bằng stem riêng.",
                   "Xuất đúng khoảng cần đo. Đối chiếu cùng mốc trong dự án gốc."),
        "taste":("Chỉ số mức âm không quyết định bản nào hay hơn.",
                 "Cân mức nghe A và B trên cùng đoạn.","Đảo thứ tự nghe và ghi điều bạn thích trước khi xem đồng hồ."),
        "missing":("Chưa có đủ tín hiệu để đo hoặc so sánh.",
                   "Bạn có thể chọn đúng đoạn âm thanh hoặc MIDI cần kiểm trên máy không?",
                   "Nếu cần so A và B, xuất cùng mốc và giữ nguyên các phần khác."),
        "evidence":(g.mismatch(q.question),"Bạn muốn kiểm bằng dữ liệu nào trên máy?",
                    "Chỉ kết luận trong phạm vi đã kiểm tra."),
    }[issue]
    answer=clarify(reason,action)
    answer.routing="restricted"
    answer.limitations=[reason]
    answer.verify=check
    if issue not in {"permission","blind"}:
        answer.conversation=q.conversation
    return answer


def clear(a: Advice) -> None:
    a.practice13=None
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


def contextual(route: g.Route, words: str) -> g.Route:
    """Distinguish an instrument in the learner's question from an example in the manual."""
    from dataclasses import replace
    if route.sid=="fl-edit":
        from coach.clauses14 import movement
        clause=movement(words,"length")
        if clause and clause.direction>0:
            return replace(route,when="Khi muốn kéo dài phần ngân mà vẫn giữ đầu nốt",
                check="Lặp hai nốt. Phần ngân đã dài hơn mà đầu nốt sau vẫn nghe rõ chưa?")
    if route.sid=="fl-swing-mix" and not re.search(r"\b(?:hi[ -]?)?hats?\b",words):
        instrument=next((name for name in ("shaker","snare","tambourine","claves") if name in words),"bộ gõ")
        return replace(route,
            hypothesis=f"Kênh {instrument} có thể đáp ứng ít hay nhiều với độ nhún chung.",
            check=f"Lặp một ô, giảm đáp ứng của riêng kênh {instrument}. Nghe xem các tiếng khác còn giữ nhịp cũ không.")
    if route.sid=="fl-arrange-clone":
        return replace(route,hypothesis="Clone trong Playlist tạo bản sao bố cục để thử thứ tự đoạn khác.")
    if route.sid=="fl-duck" and not re.search(r"\b(kick|bass|808)\b",words):
        return replace(route,
            hypothesis="Nén sidechain dùng tín hiệu từ một kênh để điều khiển độ nén trên kênh khác.",
            when="Khi một tiếng cần lùi lúc tiếng kia vào, ví dụ bass lùi theo kick",
            check="Tắt rồi bật nén ở cùng mức nghe. Kênh nhận có lùi khi tín hiệu kích đến và trở lại đúng lúc không?")
    return route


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
    from coach.tasks13 import action, operations
    tasks=operations(q.question)
    names=g.topics(q.question,q.daw)
    from .teaching import followup
    # The UI sends the last topic on every turn, even after changing tools.
    continuing=q.previous and (q.question=="ôn kiến thức" or followup(q))
    if not a.observations and not a.choices and not continuing and not a.clips:
        from coach.procedures13 import targets,rows_for,linked,exclusions
        request,omitted=exclusions(q.question)
        if omitted:
            clear(a)
            a.next_action="Bạn muốn thay đổi điều gì bằng công cụ khác trong FL Studio?"
            tasks=operations(request)
            names=g.topics(request,q.daw)
        key,anchors="",()
        unresolved=0
        if os.getenv("DAW_GRAPH12")=="1" and not agent12.on():
            try:
                ids,key,anchors=linked(request,root)
            except ERRORS:
                clear(a)
                return
        else:
            ids=targets(request,agent12.on())
            if agent12.on() and not tasks and not omitted:
                from coach.procedures13 import separate
                scoped,unresolved=separate(request)
                if scoped:
                    ids=scoped
        if len(ids)>2 and not key:
            from coach.procedures13 import separate
            local,missing=separate(request)
            if len(local)>=2 and not missing and set(local)<set(ids):
                ids=local
        current=[s.id.partition(":")[0] for s in a.sources]
        if not ids and len(current)==1 and not tasks and len(names)<=1 and current[0].startswith(("fl-style-","fl-write-")):
            # A verified exercise specific to the requested genre outranks a generic window route.
            ids=current
        preserve_multi=len(ids)==1 and len(names)>1 and (ids[0].startswith(("fl-write-","fl-style-")) or
            any(g.ROUTES[n].sid==ids[0] for n in names))
        if ids and not preserve_multi and (not tasks or len(ids)>len(tasks) and all(g.ROUTES[n].sid in ids for n in tasks)):
            if (ids==current and not names and len(ids)==1 and not agent12.on()
                    and ids!=["fl-newtone"] and not ids[0].startswith(("fl-tune-","fl-strum","fl-eq-slope","fl-polarity"))):
                return
            try:
                import time
                start=time.perf_counter()
                generation,rows=rows_for(ids,root)
                if key:
                    g.checked(root,generation,key,anchors)
                if cancelled and cancelled():
                    clear(a)
                    return
                if generation!=kb.active(root) or set(ids).intersection(kb.revoked(root)) or time.perf_counter()-start>=agent12.DEADLINE:
                    raise ValueError("revoked")
                clear(a)
                names_used=[r["title"]+" · "+r["locator"] for r in rows]
                a.summary=" → ".join(names_used)
                a.next_action=" ".join((r["section"] if r["title"] in r["section"] else r["title"]+" · "+r["section"])
                                       +". "+r["note"] for r in rows)
                if "fl-tune-ref" in ids:
                    a.next_action+=" Chọn L nếu kênh trái là tín hiệu tham chiếu."
                if "fl-tune-score" in ids:
                    a.next_action+=" Kiểm các nốt MIDI trong Piano roll bằng cách nghe cùng câu hát gốc."
                if ids==["fl-newtone"]:
                    a.next_action=("Trong NewTone, bật Advanced Edit rồi nhấp đúp nốt ngân. "
                                   "Thử thay đổi nhẹ Pitch variation của riêng nốt này. "
                                   "Giữ nguyên Formant và so độ rung với bản gốc ở cùng mức nghe.")
                a.explanation=" ".join(r.get("beginner") or "" for r in rows).strip()
                checks=[r.get("exercise",{}).get("check","") for r in rows]
                a.verify=" ".join(filter(None,checks)) or "Thử trên bản sao rồi so với bản gốc ở cùng mốc và mức nghe."
                a.limitations=["Hướng dẫn FL Studio trên Windows. Kiểm tên điều khiển với bản đang cài. Chưa đo bài nộp."]
                from coach.fit13 import plan
                if not plan(q.question,(),q.daw).permitted(" ".join([a.summary,a.next_action,a.verify,a.explanation])):
                    clear(a)
                    return
                if omitted and any(re.search(r"\b"+re.escape(name)+r"\b",
                        fold(" ".join((a.summary,a.explanation,a.next_action,a.verify)))) for name in omitted):
                    clear(a)
                    return
                if any(r.get("evidence")=="creative-option" for r in rows):
                    a.limitations=["Đây là một phương án sáng tác. Giữ lựa chọn khác nếu phù hợp câu nhạc. Chưa nghe bản thu."]
                a.missing_inputs=[]
                a.sources=[source(r) for r in rows]
                if len(rows)>1:
                    from .mix_coach import Claim
                    for chapter,ref in zip(rows,a.sources,strict=True):
                        intro=chapter["beginner"]
                        action_text=chapter["note"].removeprefix(intro).strip() or chapter["note"]
                        for role,value in (("explanation",intro),
                                           ("procedure",action_text),
                                           ("verification",chapter["exercise"]["check"])):
                            a.claims.append(Claim(kind=role,text=value,scope="knowledge",evidence=[ref.id]))
                a.scope="knowledge"
                a.topic=kb.reference(ids[0],rows[0]["section"])
                a.index_version=generation
                if len(names)==1 and ids==[g.ROUTES[names[0]].sid] and os.getenv("DAW_GRAPH12")=="1":
                    from coach import course13
                    try:
                        a.practice13=course13.practice(root,uid=g.ROUTES[names[0]].lesson)
                    except course13.ERR:
                        a.practice13=None
                if unresolved:
                    question="Bạn cần dùng công cụ nào cho phần còn lại?"
                    a.missing_inputs=[question]
                    a.next_action+=" "+question
                    a.limitations.append("Chỉ có căn cứ cho phần đã hướng dẫn.")
                if agent12.on():
                    a.trace12=[agent12.Step(goal="procedure",tool="refine",tasks=ids,ids=ids,
                        result="partial" if unresolved else "matched",covered=len(rows),total=len(ids)+unresolved,
                        next="ask" if unresolved else "finish",ms=round((time.perf_counter()-start)*1000),
                        reason="partial" if unresolved else "covered")]
                return
            except ERRORS:
                clear(a)
                return
        if omitted:
            return
    if not names:
        return
    try:
        if not enabled():
            # A single, explicit FL operation can go straight to its approved chapter.
            # Keep the richer composition, practice, multi-topic and audio flows intact.
            if (not tasks and len(names)!=1) or a.observations or a.first_song or a.choices or q.previous and q.question=="ôn kiến thức":
                return
            name=names[0]
            cues={
                "jazz":r"maj7|cmaj7|bay truong",
                "swing":r"swing|nhun|shuffle|swingmix",
                "grid":r"dau (?:tung )?(?:not|note)|onset|vi tri not|moc vao",
                "clone":r"clone|arrangements?|ban sao playlist",
            }
            if not tasks and (name not in cues or not re.search(r"\b(?:"+cues[name]+r")\b",fold(q.question))):
                return
            ids=[g.ROUTES[n].sid for n in names[:4]]
            version,rows=kb.lookup(tuple(ids),root)
            if [r["id"] for r in rows]!=ids or not all(g.safe_note(r) for r in rows):
                clear(a)
                return
            result=g.Result(version,"",names,ids,ids,rows,{})
        elif agent12.on():
            revision=kb.digest([r.model_dump() for r in a.observations])[:20]
            state=agent12.resolve(q.question,root,graph=os.getenv("DAW_GRAPH12")=="1",
                daw=q.daw,revision=revision,finding=paired(a,revision),cancelled=cancelled,
                current=lambda:kb.digest([r.model_dump() for r in a.observations])[:20])
            a.trace12=state.trace
            if state.stop!="covered":
                clear(a)
                return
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
        words=fold(q.question)
        guides=[contextual(g.ROUTES[n],words) for n in result.intents[:len(result.rows)]]
        guide=guides[0]
        if a.conversation and a.conversation.pending and {"vocal","low","hook"}<=set(result.intents):
            return
        if "grid" in tasks:
            from dataclasses import replace
            guides=[replace(r,hypothesis="Mở Piano roll của đúng kênh nhạc cụ.",when="Khi cần viết nốt",
                            exception="F7 đóng cửa sổ nếu đang mở.",check="Đối chiếu tên kênh trên cửa sổ rồi thử một phím ảo.")
                    if r.sid=="fl-piano" else r for r in guides]
            guide=guides[0]
        a.summary=guide.hypothesis
        if len(guides)>1:
            a.summary+=" "+" ".join(r.hypothesis for r in guides[1:])
        a.explanation=guide.when+". "+guide.exception
        a.next_action=primary["note"]
        if guide.sid=="fl-duck":
            a.next_action="Ví dụ với kick và bass. "+primary["note"]
        if guide.sid=="fl-swing-mix":
            a.next_action="Trong Channel Rack, chọn kênh cần giữ thẳng, dùng Set swingmix for selected để giảm đáp ứng với Global Swing."
        if guide.sid=="trap-potila":
            a.next_action="Trong Mixer, giữ kick cố định và giảm nhẹ bass trên bản sao."
        if guide.sid=="fl-peq2":
            a.next_action="Trên Insert của nhạc cụ, mở Fruity Parametric EQ 2 và hạ nhẹ một vùng."
        if tasks and set(tasks)<= {"force","length"}:
            a.explanation=" ".join(r.when+"." for r in guides)
        if tasks:
            a.next_action=" ".join(action(n,q.question,r["note"]) for n,r in zip(tasks,result.rows))
        elif agent12.on() and len(result.rows)>1:
            a.next_action+=" "+" ".join(r["note"] for r in result.rows[1:])
        a.verify=" ".join(r.check for r in guides)+" Nếu chưa rõ lợi ích, giữ bản cũ."
        a.topic=kb.reference(primary["id"],primary["section"])
        a.review_topic=a.practice=a.reflection=""
        a.scope="knowledge"
        a.lesson_id=None
        a.choices=[]
        a.claims=[]
        a.missing_inputs=[]
        a.limitations=["Chưa đo bản thu. "+r.exception for r in guides]
        if agent12.on():
            from coach.fit13 import plan
            brief=plan(q.question,result.intents,q.daw)
            if not brief.complete(a.summary,a.next_action," ".join([a.verify,a.explanation,*a.limitations])):
                clear(a)
                return
        if result.graph and len(result.intents)==1:
            from coach import course13
            try:
                a.practice13=course13.practice(root,uid=guide.lesson)
            except course13.ERR:
                a.practice13=None
        if q.level=="deep" and a.practice13:
            a.explanation+=" "+str(g.lessons()[guide.lesson]["exercise"])[:240]
    except ERRORS:
        clear(a)


def verify(root: Path, a: Advice) -> None:
    from .coaching import source
    if a.practice13:
        from coach import course13
        if course13.practice(root,uid=a.practice13.id)!=a.practice13:
            raise ValueError("practice changed")
    if not a.graph_generation and not a.trace12 and not a.practice13:
        if a.scope=="knowledge" and a.index_version and len(a.sources)>1:
            version,rows=kb.lookup(tuple(s.id.partition(":")[0] for s in a.sources),root)
            if version!=a.index_version or [source(r) for r in rows]!=a.sources:
                raise ValueError("chapters changed")
        return
    ids=tuple(s.id.partition(":")[0] for s in a.sources)
    rows=g.checked(root,a.index_version,a.graph_generation,ids)
    if not rows or [source(r) for r in rows]!=a.sources:
        raise ValueError("source changed")
