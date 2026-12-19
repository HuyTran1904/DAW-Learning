"""Local, non-recursive discovery of DAW exports. No audio decoding here."""
from dataclasses import dataclass
from pathlib import Path
from stat import S_ISREG

from .audio import MAX_UPLOAD_BYTES, MAX_UPLOAD_MIB


@dataclass(frozen=True)
class Export:
    path: Path
    size: int
    modified_ns: int
    inode: int


def inspect_export(path: Path) -> Export | None:
    info = path.lstat()
    if not S_ISREG(info.st_mode) or getattr(info, "st_reparse_tag", 0):
        return None
    return Export(path, info.st_size, info.st_mtime_ns, info.st_ino)


def recent_exports(folder: Path, formats: list[str]) -> list[Export]:
    extensions = {"." + fmt.lower() for fmt in formats}
    files = []
    for path in folder.iterdir():
        if path.suffix.lower() not in extensions or path.name.startswith((".", "~")):
            continue
        try:
            item = inspect_export(path)
        except OSError:
            continue  # A render can be renamed during enumeration.
        if item is not None:
            files.append(item)
    return sorted(files, key=lambda item: (-item.modified_ns, item.path.name.casefold()))[:10]


def read_export(item: Export) -> bytes:
    changed = "Tệp đã thay đổi. Chờ bản xuất ổn định rồi mở lại."
    if not 0 < item.size <= MAX_UPLOAD_BYTES:
        raise ValueError(f"Chọn tệp có dữ liệu và tối đa {MAX_UPLOAD_MIB} MiB.")
    if inspect_export(item.path) != item:
        raise ValueError(changed)
    with item.path.open("rb") as stream:
        data = stream.read(item.size + 1)
    if len(data) != item.size or inspect_export(item.path) != item:
        raise ValueError(changed)
    return data
