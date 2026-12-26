"""Build a review index of Streamlit calls, including non-menu actions."""
import ast
from pathlib import Path


def build(root: Path) -> str:
    rows = ["# Chỉ mục kiểm tra V1", "", "Mỗi dòng là một điểm cần đối chiếu. Nhãn động cần đọc tại nguồn.", ""]
    for path in [root / "app.py", *sorted((root / "coach").rglob("*.py"))]:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if node.func.attr in {"expander", "button", "download_button", "file_uploader",
                                  "form_submit_button", "link_button", "audio", "data_editor",
                                  "toggle", "checkbox", "selectbox", "radio", "tabs"}:
                label = ast.unparse(node.args[0])[:85] if node.args else "…"
                rows.append(f"- `{path.relative_to(root).as_posix()}:{node.lineno}` {node.func.attr} · {label}")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[1]
    (base / "docs/v2/CONTROLS.md").write_text(build(base), encoding="utf-8")
