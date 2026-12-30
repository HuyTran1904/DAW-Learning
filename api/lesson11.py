"""Grounded explanations; never give generated text access to the grader."""
from pathlib import Path
import re
import sqlite3
import os

from fastapi import Request
from starlette.concurrency import run_in_threadpool
from coach import knowledge as kb
from coach.gemini11 import Audit, Context, generate
from coach.teaching11 import LessonChoice, CONTRACT, compose, constraints, intents
from coach.intent import fold
from .mix_coach import Question, Advice
from .lesson_plan import private_text


def teach_offline(q: Question, a: Advice, root: Path) -> None:
    from .coaching import source
    from .turn36 import Conversation
    topics = intents(q.question)
    words = fold(q.question)
    if a.routing=="restricted":
        return
    if a.conversation and a.conversation.composition:
        if ("timing" in topics and constraints(q.question) and not a.clips
                and q.conversation and q.conversation.composition==a.conversation.composition):
            a.summary=f"Giữ nguyên {a.conversation.composition.tempo} BPM. Kiểm mốc vào trước khi sửa nhịp."
            a.explanation = ("Giữ nhịp đã chọn. So cú đánh đầu với lưới rồi kiểm độ trễ thu. "
                             "Nếu chỉ các phách xen kẽ lệch đều, hãy so swing với bản thẳng trước khi sửa groove.")
            a.next_action="Bật metronome, lặp một ô. Đối chiếu tiếng click đầu ô với nốt đầu trong Piano roll."
            a.verify="Tắt swing trên bản sao rồi so với bản gốc. Cả ô lệch đều hay chỉ những nốt xen kẽ thay đổi?"
            a.limitations=["Chưa có bản thu để đo độ trễ. Swing có thể là lựa chọn tạo độ nhún."]
            a.practice=a.reflection=""
            a.claims=[]
            a.sources=[]
            if q.daw in ("","FL Studio"):
                try:
                    version,rows=kb.lookup(("fl-swing-mix","fl-piano"),root)
                    a.sources=[source(row) for row in rows]
                    a.index_version=version
                except (OSError,ValueError,sqlite3.Error):
                    pass
        return
    if (q.daw not in ("","FL Studio") or a.clips or q.context!="studio"
            or q.previous and q.question=="ôn kiến thức" or a.choices or a.first_song
            or re.search(r"\b(?:ableton|audacity|reaper|logic pro|cubase|cham diem|may db|bao nhieu (?:db|hz|diem)|fl(?: studio)? 20\d\d)\b",words)):
        return
    follow=bool(q.conversation and q.conversation.pending and re.search(
        r"\b(?:con (?:phan|y|cai|van de)|tiep theo|tiep tuc|roi sao)\b",words))
    queue=list(q.conversation.pending) if follow and q.conversation else []
    if follow:
        topics=[queue.pop(0)]
    refs: list[str] = []
    if "sidechain" in topics and re.search(r"la gi|nghia|hoat dong|dung|cach|the nao|lam sao|lam the|ket noi|kich hoat",words):
        refs=["fl-duck"]
        direct="Nén sidechain dùng mức của một tín hiệu để điều khiển độ nén trên tín hiệu khác."
        explain="Ví dụ kick là nguồn kích hoạt. Đặt máy nén trên bass để bass lùi lúc kick đánh rồi trở lại giữa hai cú."
        action="Trong Mixer, gửi kick bằng Sidechain to this track tới bass. Trong Fruity Limiter của bass, chọn COMP và chọn kick làm SIDECHAIN."
        check="Tắt rồi bật nén ở cùng mức nghe. Bass có trở lại trước cú kick kế tiếp không?"
    elif "vocal" in topics and (follow or re.search(r"chim|lan|lap|mo|nho|kho nghe|khong ro|che|duoi|chut|nuot|mat loi|yeu",words)):
        refs=["fl-mixer","pop-bvs"]
        direct="Kiểm mức giọng trước khi chỉnh EQ. Giọng nhỏ và giọng bị nhạc cụ che có thể nghe khá giống nhau."
        explain="EQ tăng hoặc giảm từng vùng tần số. Nếu lời chỉ mờ khi bật một bè, hãy thử giảm nhẹ vùng cạnh tranh trên bè đó."
        action="Lặp câu khó nghe trong Playlist. Giữ giọng cố định, hạ từng bè đệm một trong Mixer."
        check="Cân mức nghe A và B ở cùng câu. Lời rõ hơn mà giọng vẫn tự nhiên không?"
        if "section" in topics and "bass" in topics:
            refs.append("pop-verse")
            queue=["vocal","bass"]
            direct="So chorus với verse trước. Chênh mức giữa hai đoạn có thể làm bạn đánh giá sai cả giọng lẫn kick."
            action="Đánh dấu đoạn cuối verse và đầu chorus. So ở mức gốc rồi cân mức nghe tạm trên bản sao."
            explain="Sau đó kiểm lời hát với từng bè đệm, rồi tắt và bật bass để nghe đầu kick. Mỗi lần chỉ đổi một yếu tố."
        if "bass" in topics:
            refs.append("trap-potila")
            check+=" So thêm độ rõ của kick khi bass vào, giữ nguyên mốc phát."
    elif "eq" in topics and re.search(r"\b(?:eq|equalizer) (?:la (?:cai )?gi|la sao|nghia la gi|dung (?:de )?lam gi)\b",words):
        refs=["fl-peq2"]
        direct="EQ là bộ cân bằng âm sắc. Nó tăng hoặc giảm một vùng tần số mà không cần đổi mức toàn bộ âm thanh."
        explain="Ví dụ giảm phần trầm của tiếng đàn có thể giúp bạn nghe phần thân tiếng mỏng đi."
        action="Mở Fruity Parametric EQ 2 trên Insert của đàn, lặp một câu và hạ nhẹ một vùng trầm."
        check="Bật và tắt EQ ở mức nghe tương đương. Bạn nghe phần nào thay đổi khi cả ban nhạc cùng chơi?"
    elif "bass" in topics and (follow or re.search(r"kick|trong tram",words) and re.search(r"bass|808",words) and re.search(r"che|lap|lan|tat|mute|ro hon|mat|mo|chim",words)):
        refs=["trap-potila","fl-mixer"]
        direct="Chưa có stem kick và bass riêng nên chưa thể xác nhận hai tiếng che nhau."
        explain="Nếu đầu kick chỉ mất rõ khi bass vào, che lấp là một giả thuyết cần thử."
        action="Đặt hai stem từ cùng mốc trong Playlist. Nghe A chỉ kick rồi B có thêm bass, giữ nguyên mức kick."
        check="Lặp cùng ô và giảm riêng bass trên bản sao. Đầu kick có rõ hơn trong toàn mix không?"
    else:
        return
    try:
        generation,rows=kb.lookup(tuple(refs),root)
    except (OSError,ValueError,sqlite3.Error):
        return
    if not set(refs).issubset({r["id"] for r in rows}):
        return
    if queue or follow:
        a.conversation=Conversation(pending=queue)
    rows.sort(key=lambda r:refs.index(r["id"]))
    a.sources=[source(r) for r in rows[:4]]
    a.index_version=generation
    # A new chapter must not inherit the old review key from the first FTS hit.
    a.topic=kb.reference(rows[0]["id"],rows[0]["section"])
    a.review_topic=""
    a.lesson_id={"fl-duck":"routing","fl-mixer":"routing","fl-peq2":"spectrum",
                 "trap-potila":"spectrum"}.get(refs[0])
    a.claims=[]
    a.summary,a.explanation,a.next_action,a.verify=direct,explain,action,check
    a.scope="knowledge"
    a.missing_inputs=[]
    a.practice=a.reflection=""
    a.limitations=["Chưa đo bản thu. Đây là phép thử nghe, chưa xác nhận nguyên nhân."]


async def augment(request: Request, q: Question, a: Advice, library: Path) -> Advice:
    from .coaching import _blocked
    if not q.cloud or q.local or q.context!="studio":
        return a
    rev = a.conversation.revision if a.conversation and a.conversation.revision else q.cloud.id.replace("-", "")[:20]
    trial=getattr(getattr(getattr(request,"app",None),"state",None),"trial12",None)
    from coach import teaching13 as t
    from coach import teaching14 as pc
    modern=t.enabled() and (not trial or trial.case.startswith("G"))
    version14=pc.enabled() and trial is not None and trial.case.startswith("H")
    if pc.enabled() and not version14:
        return a
    if version14:
        t=pc
        modern=True
    if trial and trial.case not in (("H2","H5") if version14 else ("G1","G3") if modern else ("L1","L3")):
        return a
    if trial:
        from hashlib import sha256
        rev=sha256(q.question.encode()).hexdigest()[:20]
    a.cloud=Audit(request_id=q.cloud.id, revision=rev, reason="restricted")
    if re.search(r"\b(?:cham diem|bao nhieu diem|dang nghe mu|dap an|luot x|lua chon x|tong tien|billing|the tin dung|chay script)\b",fold(q.question)):
        return a
    if (a.routing=="restricted" or any(step.next=="ask" for step in a.trace12) or private_text(q) or _blocked(q.question,q.genre) or _blocked(q.goal) or
        a.scope=="missing" and a.missing_inputs and a.conversation or
        a.conversation and a.conversation.composition or
        re.search(r"\b(?:clap|abx|dap an|nghe mu|bi an|tieng x|doan x)\b",fold(q.question))):
        return a
    from coach.gemini11 import PRIVATE
    facts=[f"M{i}|{m.metric} {m.value} {m.unit} từ {m.start} s đến {m.end} s"
           for i,m in enumerate(a.observations[:6]) if m.value is not None]
    from .retrieval12 import verify, clear, ERRORS, enabled
    from coach.graph12 import mismatch, restricted
    if mismatch(q.question):
        return a
    if enabled():
        if restricted(q.question,q.daw) or a.scope=="missing":
            return a
    if not modern and not a.graph_generation and not a.trace12 and not facts and q.daw in ("","FL Studio") and (len(intents(q.question))>1 or os.getenv("DAW_GRAPH11")=="1"):
        from coach.graph11 import retrieve
        from .coaching import source
        try:
            generation=await run_in_threadpool(kb.active)
            rows=await run_in_threadpool(retrieve,q.question,kb.DEFAULT,q.daw,os.getenv("DAW_GRAPH11")=="1")
            if generation and generation==await run_in_threadpool(kb.active) and (not a.index_version or generation==a.index_version):
                ids={s.id.split(":")[0] for s in a.sources}
                a.sources.extend(source(r) for r in rows if r["id"] not in ids)
                a.index_version=generation
        except (OSError,ValueError,sqlite3.Error):
            return a
    # Reload from the verified local generation before egress. Client-facing Source
    # fields and cached objects are not authorization to share a passage.
    notes=[]
    if a.sources:
        from .coaching import source
        def _load_verified():
            verify(kb.DEFAULT,a)
            ids=tuple(s.id.partition(":")[0] for s in a.sources[:4])
            return kb.lookup(ids,kb.DEFAULT)
        try:
            version, approved=await run_in_threadpool(_load_verified)
            current={s.id:s for s in map(source,approved)}
            if version!=a.index_version or any(current.get(s.id)!=s for s in a.sources[:4]):
                a.cloud.reason="revoked"
                return a
            notes=[s for s in a.sources[:4] if not PRIVATE.search(s.note) and len(s.note)<=400]
        except ERRORS:
            if a.graph_generation or a.trace12 or a.practice13:
                clear(a)
            a.cloud.reason="unavailable"
            return a
    if facts and not modern and not intents(q.question):
        # A descriptive measurement does not need a general how-to chapter.
        notes=[]
    if modern and (len(notes)!=len(a.sources) or len(a.observations)>len(facts) or len(facts)+len(notes)>6):
        a.cloud.reason="no_evidence"
        return a
    if a.graph_generation or a.trace12:
        facts=facts[:6-len(notes)]
    facts.extend(f"S{i}|{s.note}" for i,s in enumerate(notes))
    limits=constraints(q.question)+[s for s in a.limitations if not PRIVATE.search(s)][:2]
    if not any(f.startswith("M") for f in facts):
        limits.append("Không có số đo bài nộp. Không chẩn đoán.")
    style={"r&b":"Pop R&B","pop r&b":"Pop R&B","modern pop":"Modern Pop","trap":"Trap"}.get(q.genre.strip().lower(),"")
    context=Context(question=q.question, goal=q.goal, level=q.level, topics=intents(q.question),
                    style=style,facts=facts, constraints=limits,revision=rev)
    if not facts:
        a.cloud.reason="no_evidence"
        return a
    if version14:
        # Keep editor examples and file data local. Only the requested operation
        # and verified measurements can enter the trial.
        if trial.case=="H2":
            if [s.id.partition(":")[0] for s in notes]!=["fl-edit","fl-velocity"] or a.observations:
                return a
            context.facts=["S0|"+a.next_action.partition("Trong Channel Rack")[0].strip(),
                           "S1|Trong Channel Rack"+a.next_action.partition("Trong Channel Rack")[2]]
            if "sang phải" not in context.facts[0] or "thấp hơn" not in context.facts[1]:
                return a
        elif trial.case=="H5":
            if not all(any(o.id.startswith(label+".") for o in a.observations) for label in ("A","B")):
                return a
            context.facts=[f for f in context.facts if f.startswith("M")]
        context.constraints=[]
    if modern:
        if q.conversation and q.conversation.composition:
            return a
        from coach.tasks13 import blocked
        _,denied=blocked(fold(q.question))
        if "duck" in denied:
            context.topics=[n for n in context.topics if n!="sidechain"]
        context,refs=t.prepare(context,[s.id.split(":")[0] for s in notes])
    plan=None
    def validate(lesson: LessonChoice | t.Selection) -> None:
        nonlocal plan
        if modern:
            plan=t.assemble(context,refs,lesson,summary=a.summary,action=a.next_action,
                limitation=next(iter(a.limitations),"Chưa đo bài của bạn."),
                explanation=a.explanation if q.level=="deep" and a.explanation else a.verify,
                preserve="Giữ nguyên độ nhún và thời điểm đánh." if "swing" in denied else "Chỉ sửa một yếu tố mỗi lần, giữ bản gốc để đối chiếu.")
        else:
            plan=compose(context,lesson,summary=a.summary,action=a.next_action,
                     limitation=next(iter(a.limitations),"Chưa đo bài của bạn."),
                     required={f"S{i}" for i in range(len(notes) if a.graph_generation or a.trace12 else min(len(notes),len(context.topics)))})
        verify(kb.DEFAULT,a)
        if notes and (kb.active()!=a.index_version or any(s.id.split(":")[0] in kb.revoked(kb.DEFAULT) for s in notes)):
            raise ValueError("revoked")
    try:
        options=trial.options(context,q.cloud.epoch) if trial else {}
    except ValueError:
        a.cloud.reason="stale"
        return a
    audit,lesson=await generate(library,q.cloud,context,instruction=t.CONTRACT if modern else CONTRACT,
                                response=t.Selection if modern else LessonChoice,validate=validate,disconnected=request.is_disconnected,**options)
    if trial:
        trial.result=audit.model_dump()
    a.cloud=audit
    try:
        await run_in_threadpool(verify, kb.DEFAULT, a)
    except ERRORS:
        clear(a)
        a.cloud.reason="revoked"
        a.cloud.status="fallback"
        a.cloud.applied=[]
        return a
    if isinstance(lesson,(LessonChoice,t.Selection)) and plan:
        a.lesson11=plan
        a.mode="Gemini" if audit.status=="applied" else "Mô phỏng"
    return a
