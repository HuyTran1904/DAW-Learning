"""Seven-day planning from local due dates, prerequisites and real time budgets."""
import csv
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta, timezone
from io import StringIO
from pathlib import Path

from .curriculum import BY_ID
from .assessments import practice_evidence
from .priorities import practical_tasks
from .first_session import load_session
from .history import database
from .learning_path import learning_path
from .lesson_checks import CHECKS
from .planner import Budget, load_plan
from .progress import load_progress
from .review_calendar import ReviewItem, upcoming
from .weekly import recent_minutes, study_days


LESSON_TYPES = ("Giáo trình", "Kỹ năng đích", "Thực hành")


def _duration(item: ReviewItem) -> int:
    return CHECKS[item.skill].minutes if item.category in LESSON_TYPES else 5


@dataclass(frozen=True)
class Slot:
    day: date
    budget: Budget
    saved: bool
    logged: int | None = None
    closed: bool = False

    @property
    def capacity(self) -> int:
        return 0 if self.closed else max(0, self.budget.production - (self.logged or 0))


def remaining_slots(path: Path, slots: tuple[Slot, ...], today: date) -> tuple[Slot, ...]:
    """Apply the journal to the draft without reducing the saved daily budgets."""
    entries = study_days(path, slots[0].day, len(slots))
    if any(slot.day != entry.day for slot, entry in zip(slots, entries)):
        raise ValueError("Các ngày học phải liên tiếp.")
    return tuple(replace(s, closed=s.day < today, logged=d.actual if s.day <= today else None)
                 for s, d in zip(slots, entries))


@dataclass(frozen=True)
class Block:
    item: ReviewItem
    minutes: int
    day: date | None
    offset: int = 0

    @property
    def duration(self) -> int:
        return _duration(self.item)

    @property
    def segment(self) -> str:
        if self.minutes == self.duration:
            return ""
        return f"Phút {self.offset+1}–{self.offset+self.minutes}/{self.duration}"

    @property
    def title(self) -> str:
        return self.item.topic or BY_ID[self.item.skill].title

    @property
    def status(self) -> str:
        if self.day is None:
            return "Chưa đủ thời gian"
        if self.item.due and self.day > self.item.due:
            return f"Sau hạn {(self.day-self.item.due).days} ngày"
        return "Đã xếp"


@dataclass(frozen=True)
class Schedule:
    slots: tuple[Slot, ...]
    blocks: tuple[Block, ...]
    credited: tuple[tuple[str, int], ...] = ()

    def used(self, day: date) -> int:
        return sum(b.minutes for b in self.blocks if b.day == day)

    def calendar(self, created: datetime) -> bytes:
        """Export one transparent all-day entry per scheduled local date."""
        if created.utcoffset() is None:
            raise ValueError("Cần thời điểm xuất kèm múi giờ.")
        stamp = created.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//DAW Learning//Practice//VI"]
        for slot in self.slots:
            tasks = [b for b in self.blocks if b.day == slot.day]
            if not tasks:
                continue
            description = "\n".join(f"{b.minutes} phút · {b.item.category} · {b.title}"
                                    + (f" · {b.segment}" if b.segment else "") for b in tasks)
            text = (description.replace("\\", "\\\\").replace("\r", "").replace("\n", "\\n")
                    .replace(",", "\\,").replace(";", "\\;"))
            lines.extend(["BEGIN:VEVENT", f"UID:practice-{slot.day:%Y%m%d}@daw-learning.local",
                          f"DTSTAMP:{stamp}", f"DTSTART;VALUE=DATE:{slot.day:%Y%m%d}",
                          f"DTEND;VALUE=DATE:{slot.day+timedelta(days=1):%Y%m%d}",
                          f"SUMMARY:DAW Learning · {self.used(slot.day)} phút",
                          "DESCRIPTION:"+text, "TRANSP:TRANSPARENT", "END:VEVENT"])
        if len(lines) == 3:
            raise ValueError("Chưa có buổi nào được xếp.")
        lines.append("END:VCALENDAR")
        # Fold by octets while preserving UTF-8 code points.
        out = bytearray()
        for line in lines:
            used = 0
            for char in line:
                data = char.encode()
                if used+len(data) > 75:
                    out.extend(b"\r\n ")
                    used = 1
                out.extend(data)
                used += len(data)
            out.extend(b"\r\n")
        return bytes(out)

    def csv(self) -> bytes:
        text = StringIO(newline="")
        writer = csv.writer(text)
        writer.writerow(("Ngày", "Quỹ Production", "Phút", "Loại", "Bắt đầu từ", "Hạn", "Trạng thái",
                         "Quỹ có thể xếp", "Phần bài"))
        for slot in self.slots:
            rows = [b for b in self.blocks if b.day == slot.day]
            if not rows:
                writer.writerow((slot.day, slot.budget.production, 0, "", "", "",
                                 "Đã qua" if slot.closed else "Trống", slot.capacity, ""))
            for b in rows:
                writer.writerow((slot.day, slot.budget.production, b.minutes, b.item.category,
                                 b.title, b.item.due, b.status, slot.capacity, b.segment))
        for b in self.blocks:
            if b.day is None:
                writer.writerow((None, None, b.minutes, b.item.category, b.title, b.item.due, b.status,
                                 None, b.segment))
        return text.getvalue().encode("utf-8-sig")


def week_slots(path: Path, start: date) -> tuple[Slot, ...]:
    return tuple(Slot(d.day, d.budget or load_plan(path, d.day)[0], d.budget is not None)
                 for d in study_days(path, start, 7))


def save_week(path: Path, slots: tuple[Slot, ...], minutes: tuple[int, ...]) -> None:
    """Write all seven budgets atomically, keeping existing non-production allocations and goals."""
    if len(slots) != 7 or len(minutes) != 7:
        raise ValueError("Cần đủ bảy ngày học.")
    updates = []
    for i, (slot, production) in enumerate(zip(slots, minutes)):
        if slot.day != slots[0].day+timedelta(days=i) or type(production) is not int or production < 0:
            raise ValueError("Cần bảy ngày liên tiếp và số phút không âm.")
        b = slot.budget
        proposed = Budget(production+b.it+b.piano+b.vocal, b.it, b.piano, b.vocal)
        proposed.validate()
        updates.append((slot.day.isoformat(), proposed.total, b.it, b.piano, b.vocal))
    with database(path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        for slot in slots:
            row = conn.execute("SELECT total,it,piano,vocal FROM day_budgets WHERE day=?",
                               (slot.day.isoformat(),)).fetchone()
            if (row is not None) != slot.saved or (row and Budget(*row) != slot.budget):
                raise ValueError("Lịch đã thay đổi ở nơi khác. Mở lại lịch rồi thử lại.")
        conn.executemany("INSERT OR REPLACE INTO day_budgets VALUES(?,?,?,?,?)", updates)


def allocate_week(slots: tuple[Slot, ...], items: list[ReviewItem], target: str,
                  completed: set[str], *, practiced: dict[str, int] | None = None) -> Schedule:
    # Course deadlines can be prepared early. Quiz and ear repetitions wait until due.
    queue: list[tuple[ReviewItem, int]] = []
    lessons: set[str] = set()
    for item in sorted(items, key=lambda x: x.due or slots[0].day):
        if item.category in LESSON_TYPES:
            if item.skill in lessons:
                continue
            lessons.add(item.skill)
        queue.append((item, _duration(item)))
    # Only propose the first unmet prerequisite. Planning a block does not complete it.
    next_skill = next((k for k in learning_path(target) if k not in completed), None)
    if next_skill and next_skill not in lessons:
        queue.append((ReviewItem(None, "Kỹ năng đích", BY_ID[target].title, next_skill),
                      CHECKS[next_skill].minutes))
    credited = []
    if practiced:
        outstanding = []
        for item, minutes in queue:
            # A new assessment request or due quiz still needs its own check.
            if item.category in ("Kỹ năng đích", "Giáo trình"):
                used = min(minutes, max(0, practiced.get(item.skill, 0)))
                if used:
                    credited.append((item.skill, used))
                    minutes -= used
            if minutes:
                outstanding.append((item, minutes))
        queue = outstanding
    blocks = []
    for slot in slots:
        slot.budget.validate()
        remaining = slot.capacity
        pending = []
        ordered = sorted(queue, key=lambda pair: (
            pair[0].category == "Kỹ năng đích", pair[0].due or slot.day))
        for item, minutes in ordered:
            study = item.category in LESSON_TYPES
            if not study and item.due and item.due > slot.day:
                pending.append((item, minutes))
                continue
            duration = _duration(item)
            # Split long lessons, reserving a full ten-minute ending when possible.
            # A shorter final remainder can be completed on another day.
            while minutes and remaining >= min(10, minutes):
                used = min(25, remaining, minutes)
                if remaining >= minutes and 0 < minutes-used < 10 and minutes > 25:
                    used = minutes-10
                blocks.append(Block(item, used, slot.day, duration-minutes))
                remaining -= used
                minutes -= used
            if minutes:
                pending.append((item, minutes))
        queue = pending
    for item, minutes in queue:
        blocks.append(Block(item, minutes, None, _duration(item)-minutes))
    return Schedule(slots, tuple(blocks), tuple(credited))


def schedule(path: Path, slots: tuple[Slot, ...], *, as_of: date | None = None) -> Schedule:
    done = {k for k, value in load_progress(path).items() if value.steps == 3}
    items = upcoming(path, slots[0].day)
    assigned = {item.skill for item in items if item.category == "Giáo trình"}
    followups = practical_tasks(practice_evidence(path), done)
    for key in followups:
        if key not in assigned:
            items.append(ReviewItem(None, "Thực hành", BY_ID[key].title, key))
    practiced = recent_minutes(path, as_of) if as_of is not None else {}
    for skill in followups:
        practiced.pop(skill, None)
    return allocate_week(slots, items, load_session(path).get("target", ""), done, practiced=practiced)
