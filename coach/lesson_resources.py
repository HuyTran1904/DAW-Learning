"""Offline workbook, completion evidence and references for each curriculum path."""
from collections import Counter
import csv
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from .assessments import RATINGS
from .curriculum import BY_ID, SKILLS, Skill
from .grading_library import CATALOG
from .learning_path import learning_path
from .lesson_audio import GUIDES
from . import lesson_checks


@dataclass(frozen=True)
class Resource:
    evidence: str
    title: str
    note: str
    url: str = ""


def load_resources(path: Path = Path(__file__).with_name("lesson_resources.tsv"),
                   catalog: Path = CATALOG) -> dict[str, Resource]:
    sources = {}
    with catalog.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
        counts = Counter(row["id"] for row in rows)
        for source in rows:
            key = source["id"]
            if counts[key] > 1:
                key += "/" + source["section"]
            if key in sources or urlsplit(source["url"]).scheme != "https":
                raise ValueError(f"Nguồn tham khảo chưa rõ mục hoặc URL. {key}")
            sources[key] = source
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            skill, key, evidence = row["skill"], row["source"], row["evidence"]
            if skill in result or not evidence or not evidence.strip() or None in row:
                raise ValueError(f"Minh chứng thiếu hoặc trùng. {skill}")
            if key == "kit":
                result[skill] = Resource(evidence, "Bộ bàn giao mẫu · sources.txt và delivery.json",
                                         "Dùng hai WAV để kiểm tra mã và tra vai trò trong hồ sơ giả lập.")
            elif key in sources:
                item = sources[key]
                title = f"{item['author']} · {item['title']} · {item['section']}"
                result[skill] = Resource(evidence, title, item["note"], item["url"])
            else:
                raise ValueError(f"Không tìm thấy tài liệu của bài {skill}.")
    return result


RESOURCES = load_resources()


def validate_catalog(skills: tuple[Skill, ...] = SKILLS) -> None:
    seen: set[str] = set()
    for skill in skills:
        if not skill.id or skill.id in seen:
            raise ValueError(f"Mã bài trống hoặc trùng. {skill.id}")
        if not set(skill.prerequisites) <= seen or len(set(skill.prerequisites)) != len(skill.prerequisites):
            raise ValueError(f"Tiên quyết thiếu, trùng, sai thứ tự hoặc có vòng lặp. {skill.id}")
        seen.add(skill.id)
        check = lesson_checks.CHECKS.get(skill.id)
        if not check or check.demo not in GUIDES or check.minutes <= 0 or check.answer == check.alternative:
            raise ValueError(f"Câu hỏi hoặc audio không hợp lệ. {skill.id}")
        if not all(v and v.strip() for v in (skill.title, skill.level, skill.objective, skill.assignment,
                                            skill.assessment, check.question, check.answer,
                                            check.alternative, check.explanation)):
            raise ValueError(f"Nội dung còn trống. {skill.id}")
    if any(seen != group.keys() for group in (lesson_checks.CHECKS, lesson_checks.LESSON_GUIDES, RESOURCES)):
        raise ValueError("Danh sách bài học, câu hỏi, hướng dẫn và tài liệu chưa khớp.")


RUBRIC = ("Đánh giá riêng thao tác và cách giải thích theo ba mức. " + " · ".join(RATINGS) +
          ". Hoàn tất checklist khi đã học, làm bài và tự kiểm tra. "
          "Giữ minh chứng để đối chiếu ở lần luyện khác. Checklist và quiz không xác nhận thành thạo.")


def workbook(target: str) -> bytes:
    path = learning_path(target)
    if not path:
        raise ValueError("Không tìm thấy kỹ năng đích.")
    minutes = sum(lesson_checks.CHECKS[key].minutes for key in path)
    lines = [f"# {BY_ID[target].title}", f"{len(path)} bài · khoảng {minutes} phút", RUBRIC]
    for number, key in enumerate(path, 1):
        skill, check, guide, resource = BY_ID[key], lesson_checks.CHECKS[key], lesson_checks.LESSON_GUIDES[key], RESOURCES[key]
        lines.extend([f"## {number}. {skill.title}", f"{key} · {skill.level} · {check.minutes} phút",
                      skill.objective, guide.theory, guide.example,
                      f"Nghe trong Cây kỹ năng · {GUIDES[check.demo]}", skill.assignment,
                      f"Lỗi thường gặp · {guide.mistake}", skill.assessment,
                      f"Minh chứng · {resource.evidence}", f"Tài liệu thực hành · {resource.title}",
                      resource.note, resource.url, "- [ ] Đã học\n- [ ] Đã thực hành\n- [ ] Đã tự kiểm tra",
                      "Phiên bản, mốc nghe và kết quả đo ____________________",
                      "Điều còn chưa chắc và cách thử lại ____________________"])
    return "\n\n".join(line for line in lines if line).encode("utf-8-sig")
