"""Run from the verified, isolated bundle in an empty working directory."""
from importlib.metadata import version
import os
from pathlib import Path
import subprocess
import sys


def main() -> None:
    if sys.version_info[:2]!=(3,11) or Path("runs5").exists():
        raise ValueError("use fresh Python 3.11 staging")
    lock="v5/requirements-win311.txt" if os.name=="nt" else "v6/requirements-linux311.txt"
    for line in (Path("docs/coach-roadmap")/lock).read_text("utf8").splitlines():
        if not line or line.startswith("#"):
            continue
        name,expected=line.split("==")
        if version(name)!=expected:
            raise ValueError("wrong version of "+name)
    env=dict(os.environ,CUDA_VISIBLE_DEVICES="-1",HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
             HF_HUB_DISABLE_TELEMETRY="1",PYTHONDONTWRITEBYTECODE="1",PYTHONNOUSERSITE="1")
    subprocess.run([sys.executable,"-m","tools.rehearsal5","--device","cpu"],check=True,env=env)


if __name__=="__main__":
    main()
