"""Search local navigation targets without opening user audio or changing the database."""
from collections.abc import Iterable, Iterator
from contextlib import closing
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import sqlite3

from .curriculum import BY_ID, SKILLS
from .grading import RUBRICS
from .lesson_search import lesson_matches, normalize


@dataclass(frozen=True)
class Target:
    category: str
    title: str
    page: str
    key: str = ""
    detail: str = ""

    def label(self) -> str:
        return " · ".join(part for part in (self.category, self.title, self.detail) if part)


def local_targets(path: Path) -> Iterator[Target]:
    if not path.is_file():
        return
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True, timeout=.5)) as conn:
        tables = {name for name, in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "syllabus" in tables:
            for lesson, skill in conn.execute("SELECT lesson,skill FROM syllabus"):
                if skill in BY_ID:
                    yield Target("Giáo trình", lesson, "Cây kỹ năng", skill, BY_ID[skill].title)
        if "portfolio" in tables:
            for project, in conn.execute("SELECT project FROM portfolio ORDER BY project"):
                yield Target("Portfolio", project, "Portfolio", project)
        if "versions" in tables:
            for project, version in conn.execute("SELECT project,version FROM versions ORDER BY id DESC"):
                yield Target("Dự án", project, "Lịch sử dự án", project, version)
        if "grade_cases" in tables:
            for project, take in conn.execute("""SELECT project,take FROM grade_cases
                    WHERE json_extract(payload,'$.provenance') != 'synthetic' ORDER BY project,take"""):
                yield Target("Lượt chấm", project, "Lịch sử dự án", project, take)


def search(query: str, pages: Iterable[str], local: Iterable[Target] = ()) -> list[Target]:
    phrase = normalize(query)
    if not phrase:
        return []
    terms = phrase.split()

    def candidates() -> Iterator[Target]:
        for page in pages:
            yield Target("Trang", page, page)
        for skill in SKILLS:
            yield Target("Kỹ năng", skill.title, "Cây kỹ năng", skill.id)
        for skill, title in RUBRICS.items():
            yield Target("Bài chấm", title, "Chấm bài sản xuất", skill)
        yield from local

    # Reuse repeated project and version names only for this query.
    fold = lru_cache(maxsize=512)(normalize)
    exact: list[Target] = []
    prefixes: list[Target] = []
    partial: list[Target] = []
    for item in candidates():
        title = fold(item.title)
        detail = fold(item.detail)
        if phrase == title or phrase == detail:
            exact.append(item)
            if len(exact) == 12:
                break
        elif len(prefixes) < 12 and (title.startswith(phrase) or detail.startswith(phrase)):
            prefixes.append(item)
        elif len(prefixes) + len(partial) < 12:
            words = f"{title} {detail}"
            if item.key != item.title:
                words += " " + fold(item.key)
            if item.category == "Portfolio":
                words += " portfolio"
            if all(word in words for word in terms):
                partial.append(item)
    matched = [Target("Kỹ năng", BY_ID[key].title, "Cây kỹ năng", key)
               for key in lesson_matches(query)]
    return list(dict.fromkeys(exact + prefixes + matched + partial))[:12]
