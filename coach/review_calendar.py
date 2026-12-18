"""A forward view of existing due dates, independent of daily time allocation."""
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
import csv
from io import StringIO

from .course import deadlines, mappings
from .curriculum import BY_ID
from .ear_training import TOPICS, due_reviews
from .imitation import LESSONS
from .learning_path import learning_path
from .lesson_checks import needs_review, review_schedule
from .progress import load_progress


@dataclass(frozen=True)
class ReviewItem:
    due: date | None
    category: str
    title: str
    skill: str
    topic: str = ""

    def status(self, day: date) -> str:
        if self.due is None:
            return "Cần ôn · chưa ghi ngày"
        delta = (self.due - day).days
        if delta < 0:
            return f"Trễ {-delta} ngày"
        return "Đến hạn" if not delta else f"Còn {delta} ngày"

    def row(self, day: date) -> dict[str, str]:
        return {"Hạn": self.due.isoformat() if self.due else "", "Trạng thái": self.status(day),
                "Loại": self.category, "Nội dung": self.title,
                "Bắt đầu từ": self.topic or BY_ID[self.skill].title}


def upcoming(path: Path, day: date) -> list[ReviewItem]:
    end = day + timedelta(days=6)
    done = {k for k, entry in load_progress(path).items() if entry.steps == 3}
    items = []
    for skill, value in deadlines(mappings(path)).items():
        deadline = date.fromisoformat(value)
        if deadline <= end and skill in BY_ID and skill not in done:
            first = next(k for k in learning_path(skill) if k not in done)
            items.append(ReviewItem(deadline, "Giáo trình", BY_ID[skill].title, first))
    schedule = review_schedule(path)
    for skill, review in schedule.items():
        if review.due <= end:
            items.append(ReviewItem(review.due, "Kiến thức", BY_ID[skill].title, skill))
    for skill in needs_review(path) - schedule.keys():
        items.append(ReviewItem(None, "Kiến thức", BY_ID[skill].title, skill))
    for due, topic in due_reviews(path, end):
        if topic in TOPICS:
            items.append(ReviewItem(due, "Luyện tai", topic, TOPICS[topic].lesson, topic))
        elif topic in LESSONS:
            items.append(ReviewItem(due, "Hát và gõ", topic, LESSONS[topic], topic))
    return sorted(items, key=lambda item: (item.due or day, item.category, item.title))


def calendar_csv(items: list[ReviewItem], day: date) -> bytes:
    """Only fixed catalog titles, categories, dates and computed status leave the app."""
    if not items:
        raise ValueError("Chưa có nội dung ôn tập.")
    result = StringIO(newline="")
    writer = csv.DictWriter(result, fieldnames=list(items[0].row(day)))
    writer.writeheader()
    writer.writerows(item.row(day) for item in items)
    return result.getvalue().encode("utf-8-sig")
