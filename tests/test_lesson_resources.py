from dataclasses import replace
from pathlib import Path

import pytest

from coach.curriculum import SKILLS
from coach.learning_path import learning_path
from coach.lesson_resources import RESOURCES, load_resources, validate_catalog, workbook


def test_each_workbook_includes_prerequisites_once() -> None:
    validate_catalog()
    for skill in SKILLS:
        text = workbook(skill.id).decode("utf-8-sig")
        path = learning_path(skill.id)
        assert text.count("## ") == len(path)
        assert text.count("- [ ]") == 3 * len(path)
        indices = [text.index(f"\n{key} · ") for key in path]
        assert indices == sorted(indices)
        assert RESOURCES[skill.id].evidence in text
        assert RESOURCES[skill.id].title in text
    with pytest.raises(ValueError):
        workbook("unknown")


def test_catalog_rejects_bad_order_duplicates_and_dangling_sources(tmp_path: Path) -> None:
    for parent in ("missing", SKILLS[0].id, SKILLS[1].id):
        with pytest.raises(ValueError, match="Tiên quyết"):
            validate_catalog((replace(SKILLS[0], prerequisites=(parent,)), *SKILLS[1:]))
    with pytest.raises(ValueError, match="trùng"):
        validate_catalog((*SKILLS, SKILLS[0]))
    broken = tmp_path / "refs.tsv"
    broken.write_text("skill\tsource\tevidence\nfoo\tunknown\ttest\n", encoding="utf8")
    with pytest.raises(ValueError, match="tài liệu"):
        load_resources(broken)
