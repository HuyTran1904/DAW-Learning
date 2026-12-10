"""Rank at most three actionable tasks from saved practice evidence."""
from dataclasses import dataclass

from .curriculum import SKILLS
from .progress import LessonProgress


@dataclass(frozen=True)
class Task:
    skill: str
    action: str
    reason: str


def prioritize(progress: dict[str, LessonProgress], takes: list[tuple[str, str, dict]],
               due_dates: dict[str,str] | None = None) -> list[Task]:
    evidence: dict[str, list[str]] = {"signal_flow": [], "gain_staging": []}
    for project, version, metrics in takes:
        if "Sample peak (dBFS)" in metrics and metrics["Sample peak (dBFS)"] is None:
            evidence["signal_flow"].append(f"{project} · {version}: tín hiệu im lặng")
        elif (metrics.get("Rail hits (samples)") or 0) > 0:
            evidence["gain_staging"].append(f"{project} · {version}: {metrics['Rail hits (samples)']} mẫu chạm ngưỡng")

    done = {key for key, value in progress.items() if value.steps == 3}
    due = dict(due_dates or {})
    for item in reversed(SKILLS):
        if item.id in due and item.id not in done:
            for parent in item.prerequisites:
                due[parent] = min(due[item.id], due.get(parent,due[item.id]))
    ranked = []
    for skill in SKILLS:
        if not set(skill.prerequisites) <= done:
            continue
        saved = progress.get(skill.id, LessonProgress())
        findings = evidence.get(skill.id, [])
        if findings:
            action = ("Kiểm tra routing rồi xuất lại một câu nghe rõ." if skill.id == "signal_flow"
                      else "Nghe đoạn lớn nhất, kiểm tra gain và so sánh với bản xuất mới.")
            reason = f"Bản lưu mới nhất của {len(findings)} dự án có dấu hiệu cần kiểm tra. {findings[0]}."
            priority = (0, -len(findings))
        elif saved.steps == 3:
            continue
        else:
            if not saved.studied:
                action = skill.objective
            elif not saved.practiced:
                action = skill.assignment
            else:
                action = skill.assessment
            reason = (f"Bạn đã đánh dấu {saved.steps}/3 bước của bài này." if saved.steps else
                      "Đã hoàn tất checklist các bài tiên quyết." if skill.prerequisites else
                      "Bài nền tảng có thể bắt đầu ngay.")
            priority = (1 if saved.steps else 2, -saved.steps)
        if skill.id in due:
            reason += f" Hạn của bài hoặc bài phụ thuộc: {due[skill.id]}."
        ranked.append(((due.get(skill.id, "9999-12-31"), priority), Task(skill.id, action, reason)))
    return [task for _, task in sorted(ranked, key=lambda item: item[0])[:3]]
