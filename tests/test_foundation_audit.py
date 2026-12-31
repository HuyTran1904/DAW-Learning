from pathlib import Path
import pytest
from tools import audit_foundation
from tools.audit_foundation import audit, check_edges


def test_catalog(tmp_path: Path) -> None:
    assert audit(tmp_path / "check.csv") == []


def test_cycle_entry_and_link() -> None:
    errors = check_edges({"a": ["b"], "b": ["a", "c"]}, {"a"})
    assert len(errors) == 3


def test_catalog_reports_missing_skill_duplicate_and_bad_reference(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    read_table = audit_foundation.table

    def damaged_table(name: str) -> list[list[str]]:
        rows = [list(row) for row in read_table(name)]
        if name == "selflinks":
            return rows[1:]
        if name == "selfstudy":
            rows[0][-1] += " Z99.99"
            rows.append(rows[1].copy())
        return rows

    monkeypatch.setattr(audit_foundation, "table", damaged_table)
    out = tmp_path / "check.csv"
    errors = audit(out)
    assert any(e.startswith("Kỹ năng chưa nối ") for e in errors)
    assert any(e.startswith("Trùng ") for e in errors)
    assert any(e.endswith("→ Z99.99") for e in errors)
    assert "FAIL" in out.read_text("utf-8-sig")
