"""Only typed, locally computed findings leave the submission pipeline."""
from typing import TYPE_CHECKING
from fastapi import Request

from coach.gemini11 import Action, Context, generate
from coach.teaching11 import CONTRACT, LessonChoice, compose

if TYPE_CHECKING:
    from .studies75 import Report75
    from .review import ReviewResult


async def explain(request: Request, report: "Report75 | ReviewResult", context: Context) -> None:
    action=Action.model_validate_json(request.headers["x-coach-action"])
    trial=getattr(request.app.state,"trial12",None)
    if trial and (trial.case!="L2" or getattr(report,"kind",None)!="hats" or report.findings[0].b is None):
        return
    options=trial.options(context,action.epoch) if trial else {}
    plan=None
    def validate(choice: LessonChoice) -> None:
        nonlocal plan
        plan=compose(context,choice,summary=context.facts[0].partition("|")[2],
            action=getattr(report,"advice","") or getattr(report,"action",""),
            limitation=context.constraints[0][:300])
    audit,lesson=await generate(request.app.state.library11,action,context,response=LessonChoice,
        instruction=CONTRACT,validate=validate,
        disconnected=request.is_disconnected,**options)
    if trial:
        trial.result=audit.model_dump()
        rows=report.findings
        if (plan and audit.revision==report.revision
                and [(r.a,r.b,r.direction) for r in rows]==[(1,0,"closer"),(0,1,"farther"),(0,0,"equal"),(0,0,"equal")]
                and "240 → +30 tick" in rows[0].detail and "2160 → -24 tick" in rows[1].detail):
            from hashlib import sha256
            trial.check=sha256(plan.check.encode()).hexdigest()
            trial.identifier=report.priority
    report.cloud=audit
    if isinstance(lesson,LessonChoice) and plan:
        report.lesson11=plan


async def study(request: Request, report: "Report75", selected: str, why: bool, swing: bool) -> None:
    row=next(r for r in report.findings if r.id==selected)
    if swing and report.kind=="hats":
        report.limit+=" Lưới thẳng chỉ để đối chiếu. Swing có chủ đích cần nghe trước khi sửa."
        report.advice="Giữ bản nhún, so hi-hat với bản thẳng ở cùng tốc độ. Kiểm riêng nhát thiếu hoặc thừa trước khi dời nốt."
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
