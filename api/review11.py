"""Only typed, locally computed findings leave the submission pipeline."""
from typing import TYPE_CHECKING
import os
from coach import agent12
from coach import graph12 as graph, knowledge as kb
from .retrieval12 import ERRORS, enabled
from fastapi import Request

from coach.gemini11 import Action, Context, generate
from coach.teaching11 import CONTRACT, LessonChoice, compose

if TYPE_CHECKING:
    from .studies75 import Report75
    from .review import ReviewResult


async def explain(request: Request, report: "Report75 | ReviewResult", context: Context) -> None:
    action=Action.model_validate_json(request.headers["x-coach-action"])
    trial=getattr(request.app.state,"trial12",None)
    from coach import teaching13 as t
    from coach import teaching14 as pc
    modern=t.enabled() and (not trial or trial.case.startswith("G"))
    version14=pc.enabled() and trial is not None and trial.case.startswith("H")
    if pc.enabled() and not version14:
        return
    if version14:
        t=pc
        modern=True
    if trial and (trial.case!=("H4" if version14 else "G2" if modern else "L2") or getattr(report,"kind",None)!="hats" or report.findings[0].b is None):
        return
    def current() -> None:
        if version14 and context.revision!=report.revision:
            raise ValueError("changed")
        if item:=getattr(report,"practice13",None):
            from coach import course13
            if course13.practice(kb.DEFAULT,uid=item.id)!=item:
                raise ValueError("practice changed")
        if getattr(report,"graph_generation","") or getattr(report,"trace12",[]):
            graph.checked(kb.DEFAULT,report.index_version,report.graph_generation,
                          tuple(s.id.split(":")[0] for s in report.sources12))
    limits=context.constraints.copy()
    if modern:
        sources=[s.id.split(":")[0] for s in getattr(report,"sources12",())]
        context,refs=t.prepare(context,sources)
    try:
        options=trial.options(context,action.epoch) if trial else {}
    except ValueError:
        return
    plan=None
    def validate(choice: LessonChoice | t.Selection) -> None:
        nonlocal plan
        current()
        if modern:
            plan=t.assemble(context,refs,choice,summary=context.facts[0].partition("|")[2],
                action=getattr(report,"advice","") or getattr(report,"action",""),
                limitation=limits[0][:300],preserve="Giữ cùng đoạn và cùng mốc thời gian.",
                explanation=" ".join(f.partition("|")[2] for f in context.facts[1:] if f.startswith("M"))
                    or "Chỉ đối chiếu đúng vị trí này. Nghe trong cả câu trước khi quyết định sửa.")
            return
        plan=compose(context,choice,summary=context.facts[0].partition("|")[2],
            action=getattr(report,"advice","") or getattr(report,"action",""),
            limitation=limits[0][:300],required={x.split("|")[0] for x in context.facts})
    try:
        current()
    except ERRORS:
        report.trace12=[]
        report.sources12=[]
        report.practice13=None
        return
    audit,lesson=await generate(request.app.state.library11,action,context,response=t.Selection if modern else LessonChoice,
        instruction=t.CONTRACT if modern else CONTRACT,validate=validate,
        disconnected=request.is_disconnected,**options)
    if trial:
        trial.result=audit.model_dump()
        rows=report.findings
        expected=("240 → -17 tick","2160 → +38 tick") if modern else ("240 → +30 tick","2160 → -24 tick")
        if (plan and audit.revision==report.revision
                and [(r.a,r.b,r.direction) for r in rows]==[(1,0,"closer"),(0,1,"farther"),(0,0,"equal"),(0,0,"equal")]
                and expected[0] in rows[0].detail and expected[1] in rows[1].detail):
            from hashlib import sha256
            trial.check=sha256(plan.check.encode()).hexdigest()
            trial.identifier=report.priority
    report.cloud=audit
    try:
        current()
    except ERRORS:
        report.trace12=[]
        report.sources12=[]
        report.practice13=None
        audit.status,audit.reason,audit.applied="fallback","revoked",[]
        return
    if isinstance(lesson,(LessonChoice,t.Selection)) and plan:
        report.lesson11=plan


async def study(request: Request, report: "Report75", selected: str, why: bool, swing: bool) -> None:
    row=next(r for r in report.findings if r.id==selected)
    if swing and report.kind=="hats":
        report.limit+=" Lưới thẳng chỉ để đối chiếu. Swing có chủ đích cần nghe trước khi sửa."
        report.advice="Giữ bản nhún, so hi-hat với bản thẳng ở cùng tốc độ. Kiểm riêng nhát thiếu hoặc thừa trước khi dời nốt."
    if enabled():
        from .coaching import source
        from starlette.concurrency import run_in_threadpool
        query={"voices":"Xếp bè R&B","hats":"Swing hi-hat" if swing else "Vị trí nốt so với lưới",
               "hook":"So hook và verse"}[report.kind]
        try:
            if agent12.on():
                turn=await run_in_threadpool(agent12.resolve,query,kb.DEFAULT,
                    graph=os.getenv("DAW_GRAPH12")=="1",revision=report.revision,
                    current=lambda:report.revision,finding=row.metric)
                if turn.stop!="covered":
                    return
                report.trace12=turn.trace
                result=turn.result
            else:
                result=await run_in_threadpool(graph.search,query,kb.DEFAULT)
            if result.rows:
                from coach import course13
                try:
                    report.practice13=await run_in_threadpool(course13.practice,kb.DEFAULT,uid=graph.ROUTES[result.intents[0]].lesson)
                except course13.ERR:
                    report.practice13=None
                report.sources12=[source(r) for r in result.rows]
                report.index_version=result.generation
                report.graph_generation=result.graph
        except ERRORS:
            return
    if not request.headers.get("x-coach-action"):
        return
    assert row.metric is not None
    metric=row.metric.describe(report.revision)
    constraints=[report.limit[:340]]
    if report.kind=="hats":
        import re
        # Timing descriptions are computed by align() at PPQ 480, never from file labels.
        for item in report.findings:
            shifts=re.findall(r"\d+ → [+-]\d+ tick",item.detail)
            if shifts:
                constraints.append(f"Ô {item.bar} · "+", ".join(shifts[:3]))
            if len(constraints)>=4:
                break
    if request.headers.get("x-share-repeat")=="1":
        constraints.append("Học viên báo đã gặp lại vị trí này, cần thử lại độc lập.")
    facts=["M0|"+metric]
    if row.b is not None and row.direction in {"closer","farther"}:
        other=next((r for r in report.findings if r.id!=selected and r.direction in {"closer","farther"}
                    and r.direction!=row.direction),None)
        if other and other.metric:
            facts.append("M1|"+other.metric.describe(report.revision))
            constraints.append("Có vị trí khác thay đổi theo chiều khác. Không suy rộng cho toàn bài.")
    # A request about a single measured position needs only that reading.
    # Keep the associated practice chapter local in the legacy why flow.
    from coach.teaching13 import enabled as use_frame
    if not why or use_frame():
        facts.extend(f"S{i}|{s.note}" for i,s in enumerate(report.sources12))
    await explain(request,report,Context(question="Vì sao ở vị trí này?" if why else "Nên thử gì trước?",
        style={"hats":"Trap","voices":"Pop R&B","hook":"Modern Pop"}[report.kind],
        facts=facts,goal=report.goal,revision=report.revision,constraints=constraints))


async def studio(request: Request, report: "ReviewResult", revision: str, kind: str) -> None:
    if not request.headers.get("x-coach-action") or not report.metric:
        return
    scope=report.metric.setup
    fact=(scope+" · "+report.evidence).replace("/", " trên ")
    if len(fact)>400:
        return
    await explain(request,report,Context(question="Nên thử gì trên bản sao trong FL Studio?",
        goal=kind,revision=revision,facts=["M0|"+fact],constraints=[report.limitation[:360]]))
