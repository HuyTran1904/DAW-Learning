"""Only typed, locally computed findings leave the submission pipeline."""
from typing import TYPE_CHECKING
from fastapi import Request

from coach.gemini11 import Action, Context, generate
from coach.teaching11 import INSTRUCTION, VERSION, TeachingPlan, verify

if TYPE_CHECKING:
    from .studies75 import Report75
    from .review import ReviewResult


async def explain(request: Request, report: "Report75 | ReviewResult", context: Context) -> None:
    action=Action.model_validate_json(request.headers["x-coach-action"])
    audit,lesson=await generate(request.app.state.library11,action,context,response=TeachingPlan,
        instruction=VERSION+"\n"+INSTRUCTION,validate=lambda l:verify(context,l),
        disconnected=request.is_disconnected)
    report.cloud=audit
    if isinstance(lesson,TeachingPlan):
        report.lesson11=lesson


async def study(request: Request, report: "Report75", selected: str, why: bool, swing: bool) -> None:
    row=next(r for r in report.findings if r.id==selected)
    if swing and report.kind=="hats":
        report.limit+=" Lưới thẳng chỉ để đối chiếu. Swing có chủ đích cần nghe trước khi sửa."
        report.advice="Giữ bản nhún, so hi-hat với bản thẳng ở cùng tốc độ. Kiểm riêng nhát thiếu hoặc thừa trước khi dời nốt."
    if not request.headers.get("x-coach-action"):
        return
    metric=f"{row.id} · ô {row.bar} · lệch so với đích A {row.a:+} {row.unit}"
    if row.b is not None:
        metric+=f", B {row.b:+} {row.unit}"
    constraints=[report.limit[:340]]
    if request.headers.get("x-share-repeat")=="1":
        constraints.append("Học viên báo đã gặp lại vị trí này, cần thử lại độc lập.")
    if row.b is not None:
        change=abs(row.b)-abs(row.a)
        status="gần đích hơn" if change<0 else "xa đích hơn" if change>0 else "cùng độ lệch tuyệt đối"
        metric+=f" · B {status}"
        if any(abs(r.b)>abs(r.a) for r in report.findings if r.id!=selected and r.b is not None):
            constraints.append("Có vị trí khác xa đích hơn. Không suy rộng thay đổi này cho toàn bài.")
    await explain(request,report,Context(question="Vì sao ở vị trí này?" if why else "Nên thử gì trước?",
        style={"hats":"Trap","voices":"Pop R&B","hook":"Modern Pop"}[report.kind],
        facts=["M0|"+metric],goal=report.goal,revision=report.revision,constraints=constraints))


async def studio(request: Request, report: "ReviewResult", revision: str, kind: str) -> None:
    if not request.headers.get("x-coach-action") or not report.metric:
        return
    scope=report.metric.setup
    fact=(scope+" · "+report.evidence).replace("/", " trên ")
    if len(fact)>400:
        return
    await explain(request,report,Context(question="Nên thử gì trên bản sao trong FL Studio?",
        goal=kind,revision=revision,facts=["M0|"+fact],constraints=[report.limitation[:360]]))
