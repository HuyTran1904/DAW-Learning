"""Pick the export folder on the local desktop before starting Streamlit."""
import os
from pathlib import Path
import subprocess
import sys


def start(folder: str) -> int:
    return subprocess.call(
        [sys.executable, "-m", "streamlit", "run", "app.py", "--server.address", "127.0.0.1"],
        cwd=Path(__file__).parent, env=dict(os.environ, COACH_EXPORT_DIR=folder),
    )


def console_exports() -> int:
    try:
        value = input("Thư mục xuất audio cục bộ, Enter để hủy > ").strip().strip('"')
        if not value:
            return 0
        folder = Path(value).resolve(strict=True)
        if not folder.is_dir():
            raise ValueError("Hãy chọn thư mục chứa bản xuất.")
        return start(str(folder))
    except EOFError:
        return 0
    except (ValueError, OSError) as exc:
        print(f"Không thể mở thư mục. {exc}")
        return 1


def main() -> int:
    try:
        from tkinter import Tk, TclError, filedialog
    except ImportError:
        print("Thieu Tcl/Tk. Dung start-exports.cmd --console")
        return 1
    try:
        root = Tk()
    except TclError:
        print("Khong mo duoc hop thoai. Dung start-exports.cmd --console")
        return 1
    root.withdraw()
    try:
        folder = filedialog.askdirectory(parent=root, title="Chọn thư mục xuất audio của FL Studio",
                                         mustexist=True)
    finally:
        root.destroy()
    if not folder:
        return 0
    return start(folder)


if __name__ == "__main__":
    raise SystemExit(console_exports() if sys.argv[1:] == ["--console"] else main())
