"""Offline installation checks. Never open the learner's database."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys


def check_install() -> str:
    import streamlit
    from .audio import analyze
    from .curriculum import BY_ID
    from .lesson_resources import validate_catalog
    from .lesson_search import load_terms
    from .grading_library import index
    from .lesson_audio import lesson_demo
    from .midi_reference import midi_voices, octave_example

    validate_catalog()
    load_terms()
    for asset in ("studio.css", "player.css", "abx.js", "abx_bridge/index.html"):
        if not (Path(__file__).parent/"assets"/asset).read_text(encoding="utf-8").strip():
            raise ValueError(f"Thiếu tài nguyên Studio · {asset}")
    if analyze(lesson_demo("octave")).peak <= 0 or not midi_voices(octave_example()):
        raise ValueError("Không đọc được bài mẫu WAV hoặc MIDI.")
    with closing(sqlite3.connect(":memory:")) as conn:
        index(conn)
        sources = conn.execute("SELECT count(*) FROM grade_sources").fetchone()[0]
        if not sources:
            raise ValueError("Thiếu tài liệu chấm bài.")
    return f"Streamlit {streamlit.__version__} · {len(BY_ID)} bài · {sources} mục tài liệu · WAV, MIDI, SQLite OK"


def has_tcl() -> bool:
    try:
        import tkinter
    except ImportError:
        return False
    try:
        tkinter.Tcl()
    except (RuntimeError, tkinter.TclError):
        return False
    return True


def main() -> int:
    try:
        print(check_install())
    except (ImportError, OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
        print(f"Kiểm tra cài đặt thất bại. {exc}", file=sys.stderr)
        return 1
    if not has_tcl():
        print("Thiếu Tcl/Tk. Dùng restore.cmd --console và start-exports.cmd --console hoặc mở start.cmd.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
