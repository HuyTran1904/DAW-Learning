from pathlib import Path
import sqlite3
import sys

from coach.restore import restore, RestoreCancelled


def console_restore(target: Path) -> int:
    def confirm(counts: dict[str, int]) -> bool:
        print(f"{source} -> {target}")
        for label, count in counts.items():
            print(f"{label} · {count}")
        print("Dừng ứng dụng trước khi thay toàn bộ thư viện. Thư viện cũ sẽ được sao lưu riêng.")
        return input("Gõ RESTORE để thay dữ liệu hoặc Enter để hủy > ").strip() == "RESTORE"

    try:
        value = input("Đường dẫn bản sao SQLite, Enter để hủy > ").strip().strip('"')
        if not value:
            return 0
        source = Path(value).resolve(strict=True)
        previous = restore(source, target, confirm=confirm)
        if previous:
            print(f"Thư viện cũ ở {previous}")
        print("Đã khôi phục. Mở lại bằng start.cmd.")
        return 0
    except (RestoreCancelled, EOFError):
        print("Đã hủy.")
        return 0
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"Không thể khôi phục. {exc}")
        return 1


def main() -> int:
    try:
        from tkinter import Tk, TclError, filedialog, messagebox
    except ImportError:
        print("Thieu Tcl/Tk. Dung restore.cmd --console")
        return 1
    try:
        root = Tk()
    except TclError:
        print("Khong mo duoc hop thoai. Dung restore.cmd --console")
        return 1
    root.withdraw()
    try:
        selected = filedialog.askopenfilename(title="Chọn bản sao DAW Learning",
                                             filetypes=[("SQLite", "*.sqlite3 *.db")])
        if not selected:
            return 0
        target = Path(__file__).resolve().with_name("practice.sqlite3")
        def confirm(counts: dict[str, int]) -> bool:
            summary = "\n".join(f"{name} · {value}" for name, value in counts.items())
            return messagebox.askyesno("Khôi phục thư viện",
                f"Bản sao đã kiểm tra\n{selected}\n\n{summary}\n\n"
                "Dừng ứng dụng trước khi tiếp tục. Thư viện cũ sẽ được sao lưu riêng. "
                "Thay toàn bộ thư viện hiện tại bằng bản sao này?", default="no")

        previous = restore(Path(selected), target, confirm=confirm)
        detail = f"\nBản sao trước khi khôi phục ở {previous}" if previous else ""
        messagebox.showinfo("Đã khôi phục", "Mở lại ứng dụng bằng start.cmd."+detail)
        return 0
    except RestoreCancelled:
        return 0
    except (OSError, sqlite3.Error, ValueError) as exc:
        messagebox.showerror("Không thể khôi phục", str(exc))
        return 1
    finally:
        root.destroy()


if __name__ == "__main__":
    if sys.argv[1:] == ["--console"]:
        raise SystemExit(console_restore(Path(__file__).resolve().with_name("practice.sqlite3")))
    raise SystemExit(main())
