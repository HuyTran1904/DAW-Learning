"""Install pinned wheels and npm cache into a fresh private Windows source tree."""
import os
from pathlib import Path
import shutil
import subprocess
import sys


def main() -> None:
    root=Path.cwd()
    target=Path(os.environ["DAW_RUN"])/"clean"
    target.mkdir()
    files=subprocess.check_output(["git","ls-files","-z","--","api","coach","frontend","tools",
                                   "requirements*","pyproject.toml","start-v2.cmd",
                                   "docs/coach-roadmap/v5/requirements-win311.txt",
                                   "docs/coach-roadmap/v5/prices.json","docs/coach-roadmap/v6/prices.json",
                                   "docs/coach-roadmap/v6/requirements-linux311.txt"],encoding="utf8")
    for name in files.split("\0"):
        if not name:
            continue
        out=target/name
        out.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/name,out)
    def run(*cmd: str) -> None:
        print(*cmd,flush=True)
        subprocess.run(cmd,cwd=target,check=True)
    run(sys.executable,"-m","venv",".venv")
    python=str(target/".venv/Scripts/python.exe")
    run(python,"-m","pip","install","--disable-pip-version-check","--no-index",
        "--find-links",str(root/".local-grading/rc-wheels"),"--find-links",str(root/".local-grading/v2-wheels"),
        "-r","requirements-win311.lock","-r","requirements-v2.txt","-c","requirements-v2-win311.lock")
    run(python,"-m","pip","check")
    run("npm.cmd","--prefix","frontend","ci","--offline","--no-audit","--no-fund")
    run("npm.cmd","--prefix","frontend","run","build")
    run(python,"-m","tools.coach_kb","build")
    run(python,"-c","from api.labs37 import catalog; assert len(catalog())==35")
    run(python,"-m","tools.train5","readiness")
    run(python,"-m","tools.train5","package")
    run(python,"-m","tools.preview40")


if __name__=="__main__":
    main()
