"""Local first-action evaluation, independent of Streamlit and Ollama."""
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sqlite3

from .curriculum import BY_ID
from .goal_questions import Action, first_action, words
from .grading_library import index, retrieve
from .lesson_search import lesson_matches
from .mentor import source_skill


@dataclass(frozen=True)
class Response:
    action: Action | None
    lessons: list[str]
    notes: list[dict[str, str]]

    @property
    def intent(self) -> str:
        if self.action:
            return self.action.intent
        return "lesson" if self.lessons else "outside"


def respond(conn: sqlite3.Connection | None, query: str, previous: str = "") -> Response:
    action = first_action(query, previous)
    if action:
        return Response(action, [action.lesson] if action.lesson else [], [])
    notes = retrieve(conn, query, limit=3) if conn is not None else []
    lessons = list(dict.fromkeys(lesson_matches(query) + [source_skill(row) for row in notes]))
    return Response(None, lessons, notes)


HOLDOUT_HEADER = ("question", "intent", "lesson", "split", "family", "source_id", "section")
INTENTS = frozenset("pattern clone tune_808 balance midi_input midi_record midi_export "
                    "hat_roll pocket eq grade lesson clarify outside mouse mouse_silent".split())
MANUAL_PAGES = frozenset("menu_patterns playlist mixer pianoroll envsettings_midi channelrack "
                         "fformats_save_export recording_scores plugins/Fruity%20Parametric%20EQ%202".split())


def category(intent: str) -> str:
    return intent if intent in ("clarify", "outside") else "action"


def evaluate(conn: sqlite3.Connection, data: bytes, locked: str, *, independent: bool = False) -> dict:
    if sha256(data).hexdigest() != locked.lower():
        raise ValueError("Nhãn đã thay đổi. Đối chiếu bản CSV đã khóa.")
    if len(data) > 128*1024:
        raise ValueError("Tối đa 128 KiB.")
    header = list(HOLDOUT_HEADER if independent else HOLDOUT_HEADER[:3])
    valid_sources: set[tuple[str, str]] = set()
    if independent:
        valid_sources.update(("manual", page) for page in MANUAL_PAGES)
        valid_sources.update((sid, section) for sid, section in conn.execute("SELECT id,section FROM grade_sources"))
    try:
        rows = csv.reader(StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        if next(rows, []) != header:
            raise ValueError("Dùng tiêu đề " + ",".join(header))
        records = [(rows.line_num, row) for row in rows if row]
    except (UnicodeDecodeError, csv.Error) as exc:
        raise ValueError("Kiểm tra mã UTF-8 và dấu ngoặc kép trong CSV.") from exc
    counts = {k: [0, 0] for k in ("action", "lesson", "clarify", "outside", "fts_first_lesson")}
    failed: list[int] = []
    seen: set[str] = set()
    families: dict[str, str] = {}
    cases = []
    for line, row in records:
        if len(row) != len(header):
            raise ValueError(f"Kiểm tra dòng {line}.")
        query, intent, lesson = (v.strip() for v in row[:3])
        key = words(query)
        if (not key or key in seen or len(query)>500 or intent not in INTENTS or (intent == "lesson" and not lesson) or (lesson and lesson not in BY_ID)
                or (intent in ("outside","clarify") and lesson)):
            raise ValueError(f"Câu hoặc nhãn không hợp lệ ở dòng {line}.")
        seen.add(key)
        source = section = ""
        if independent:
            split, family, source, section = (v.strip() for v in row[3:])
            family = words(family)
            if split not in {"dev", "test"} or not family or families.setdefault(family, split) != split:
                raise ValueError(f"Nhóm thiếu hoặc trùng giữa hai tập ở dòng {line}.")
            if (source or section) and (category(intent) != "action" or (source, section) not in valid_sources):
                raise ValueError(f"Kiểm tra cặp ID và mục nguồn ở dòng {line}.")
            if split == "dev":
                continue
        cases.append((line, query, intent, lesson, source, section))
    if independent:
        groups = [category(case[2]) for case in cases]
        if "dev" not in families.values() or [groups.count(k) for k in ("action", "clarify", "outside")] != [40, 10, 10]:
            raise ValueError("Cần có tập dev riêng và tập test gồm 40 câu có đáp án, 10 cần hỏi lại, 10 ngoài phạm vi.")
        counts["source_top3"] = [0, 0]
    source_misses = []
    for line, query, intent, lesson, source, section in cases:
        answer = respond(conn, query)
        if source:
            hits = ([("manual", page) for page in answer.action.pages] if answer.action else
                    [(note["id"], note["section"]) for note in answer.notes])
            match = (source, section) in hits[:3]
            counts["source_top3"][1] += 1
            counts["source_top3"][0] += int(match)
            if not match:
                source_misses.append(line)
        group = category(intent)
        counts[group][1] += 1
        counts[group][0] += int(answer.intent == intent)
        correct = (answer.lessons or [""])[0] == lesson
        if lesson:
            counts["lesson"][1] += 1
            counts["lesson"][0] += int(correct)
            baseline = retrieve(conn, query, limit=1)
            counts["fts_first_lesson"][1] += 1
            counts["fts_first_lesson"][0] += int(bool(baseline) and source_skill(baseline[0]) == lesson)
        if not correct or answer.intent != intent:
            failed.append(line)
    if not seen:
        raise ValueError("Chưa có câu hỏi.")
    report = {"counts": counts, "failed_lines": failed, "sha256": locked}
    if independent:
        report.update(source_failed_lines=source_misses, manual_audit="pending")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("labels", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--independent", action="store_true", help="Kiểm tra tách nhóm và cơ cấu 40/10/10")
    args = parser.parse_args()
    with sqlite3.connect(":memory:") as connection:
        index(connection)
        print(json.dumps(evaluate(connection, args.labels.read_bytes(), args.sha256, independent=args.independent), indent=2))
