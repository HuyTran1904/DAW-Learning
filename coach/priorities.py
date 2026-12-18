"""Rank actionable tasks from saved practice evidence."""
from dataclasses import dataclass
from datetime import date

from .curriculum import BY_ID, SKILLS
from .assessments import PracticeEvidence
from .learning_path import learning_path
from .progress import LessonProgress
from .version_analysis import listening_points, priority_skill


@dataclass(frozen=True)
class Task:
    skill: str
    action: str
    reason: str
    lesson: bool = False
    credited: int = 0
    remaining: int | None = None


def practical_tasks(records: dict[str, PracticeEvidence], done: set[str]) -> dict[str, Task]:
    result = {}
    for key, row in records.items():
        if not row.needs_practice:
            continue
        first = next((s for s in learning_path(key) if s not in done), key)
        if first == key:
            result[first] = Task(key, row.action, row.reason)
        elif first not in result:
            result[first] = Task(first, BY_ID[first].assignment,
                                 f"Bài nền cho {BY_ID[key].title}. {row.reason}")
    return result


def prioritize(progress: dict[str, LessonProgress], takes: list[tuple[str, str, dict]],
               due_dates: dict[str, str] | None = None, *,
               study_day: date | None = None, quiz_review: set[str] | None = None,
               target: str = "", scheduled: dict[str, date] | None = None,
               practice: dict[str, PracticeEvidence] | None = None,
               limit: int | None = 3) -> list[Task]:
    route = learning_path(target)
    evidence: dict[str, list[str]] = {"signal_flow": [], "gain_staging": [],
                                     "stereo_width": [], "intersample_peak": []}
    for project, version, metrics in takes:
        if "Sample peak (dBFS)" in metrics and metrics["Sample peak (dBFS)"] is None:
            evidence["signal_flow"].append(f"{project} · {version}: tín hiệu im lặng")
        elif (metrics.get("Rail hits (samples)") or 0) > 0:
            evidence["gain_staging"].append(f"{project} · {version}: {metrics['Rail hits (samples)']} mẫu chạm ngưỡng")

        else:
            problem = priority_skill(metrics)
            if problem in ("stereo_width", "intersample_peak"):
                for point in listening_points(metrics):
                    if point.skill == problem:
                        evidence[problem].append(f"{project} · {version} · {point.start:.3f} s. "
                                                 f"{point.evidence} {point.limitation}")
                        break

    done = {key for key, value in progress.items() if value.steps == 3}
    followups = practical_tasks(practice or {}, done)
    due = {skill: target for skill, target in (due_dates or {}).items() if skill not in done}
    for item in reversed(SKILLS):
        if item.id in due and item.id not in done:
            for parent in item.prerequisites:
                if parent not in done:
                    due[parent] = min(due[item.id], due.get(parent, due[item.id]))
    ranked = []
    for skill in SKILLS:
        if not set(skill.prerequisites) <= done:
            continue
        saved = progress.get(skill.id, LessonProgress())
        findings = evidence.get(skill.id, [])
        revisit = skill.id in (quiz_review or ())
        review_date = (scheduled or {}).get(skill.id)
        if findings:
            action = {
                "signal_flow": "Kiểm tra routing rồi xuất lại một câu nghe rõ.",
                "gain_staging": "Nghe đoạn lớn nhất, kiểm tra gain và so sánh với bản xuất mới.",
                "stereo_width": "Nghe lại mốc đã đo ở stereo và mono rồi thử tắt từng lớp trong Mixer.",
                "intersample_peak": "Đo lại sau limiter với meter true peak và kiểm tra tệp đã xuất.",
            }[skill.id]
            reason = f"Bản lưu mới nhất của {len(findings)} dự án có dấu hiệu cần kiểm tra. {findings[0]}."
            priority = (0, -len(findings))
        elif skill.id in followups:
            task = followups[skill.id]
            action, reason = task.action, task.reason
            priority = (1, 0)
        elif revisit:
            action = "Nghe lại cặp A/B, giải thích lựa chọn rồi làm lại câu hỏi kiến thức."
            reason = "Đáp án đã lưu gần nhất của bài này chưa đúng."
            priority = (1, 0)
        elif review_date:
            action = "Tự trả lời lại trước khi xem giải thích, rồi kiểm tra bằng mẫu A/B."
            reason = f"Đến lịch ôn kiến thức từ ngày {review_date:%d/%m/%Y}."
            priority = (2, review_date.toordinal())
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
        deadline = due.get(skill.id)
        days_left = (date.fromisoformat(deadline) - study_day).days if deadline and study_day else None
        if deadline:
            reason += f" Hạn của bài hoặc bài phụ thuộc: {deadline}."
        if days_left is not None:
            if days_left < 0:
                reason += f" Đã quá hạn {-days_left} ngày."
            elif days_left == 0:
                reason += " Đến hạn trong ngày học này."
            else:
                reason += f" Còn {days_left} ngày."
        if deadline and (days_left is None or days_left <= 7):
            tier = 0
        elif findings:
            tier = 1
        elif revisit or skill.id in followups:
            tier = 2
        elif review_date:
            tier = 3
        else:
            tier = 4
        if skill.id in route:
            reason += (f" Bài này thuộc lộ trình đến {BY_ID[target].title}."
                       if skill.id != target else " Đây là kỹ năng đích bạn đã chọn.")
        focus = 0 if tier == 4 and skill.id in route else 1
        order = route.index(skill.id) if focus == 0 else 0
        lesson = not (findings or skill.id in followups or revisit or review_date)
        ranked.append(((tier, focus, deadline or "9999-12-31", priority, order),
                       Task(skill.id, action, reason, lesson=lesson)))
    return [task for _, task in sorted(ranked, key=lambda item: item[0])[:limit]]
