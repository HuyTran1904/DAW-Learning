"""Hash the actual PC checkout, dependencies and Edge used for resumable checks."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys


def fingerprint() -> str:
    digest=sha256(sys.version.encode())
    def add(path:Path) -> None:
        digest.update(path.as_posix().encode("utf8")+b"\0")
        if not path.is_file():
            digest.update(b"missing")
            return
        with path.open("rb") as stream:
            while chunk:=stream.read(1024*1024):
                digest.update(chunk)
    names=subprocess.check_output(["git","ls-files","-z","--cached","--others","--exclude-standard"])
    for name in sorted(set(names.split(b"\0"))-{b""}):
        add(Path(name.decode("utf8")))
    for package in (Path("frontend/node_modules"),Path(sys.prefix)/"Lib/site-packages"):
        if not package.is_dir():
            raise FileNotFoundError(package)
        # NTFS directory entries already contain length and write time. Combine
        # the installed tree with the content hashes in RECORD / .package-lock.
        todo=[package]
        while todo:
            for entry in sorted(os.scandir(todo.pop()),key=lambda x:x.name):
                if entry.is_dir(follow_symlinks=False):
                    if entry.name not in (".vite",".vite-temp","__pycache__",".cache"):
                        todo.append(entry.path)
                elif not entry.name.endswith((".pyc",".pyo")):
                    stat=entry.stat()
                    digest.update(repr((entry.path,stat.st_size,stat.st_mtime_ns)).encode("utf8"))
                    if entry.name in ("RECORD","METADATA",".package-lock.json"):
                        add(Path(entry.path))
    add(Path(sys.executable))
    add(Path(subprocess.check_output(["node","-p","process.execPath"],text=True).strip()))
    edges=[Path(os.environ[key])/"Microsoft/Edge/Application/msedge.exe"
           for key in ("ProgramFiles(x86)","ProgramFiles","LOCALAPPDATA") if key in os.environ]
    edge=next(path for path in edges if path.is_file())
    add(edge)
    for dll in sorted(edge.parent.glob("*/msedge.dll")):
        add(dll)
    return digest.hexdigest()


if __name__=="__main__":
    print(fingerprint())
