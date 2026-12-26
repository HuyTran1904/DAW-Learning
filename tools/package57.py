"""Local allowlist bundle. Product data and deployable adapters never travel with the rehearsal."""
from __future__ import annotations

from pathlib import Path
import json
import shutil

from .peft57 import PROFILES,checksum
from .rehearsal5 import write

FILES=("tools/rehearsal5.py","docs/coach-roadmap/v5/requirements-win311.txt")
PLAN="linux-planning-only.json"


def build(root: Path) -> dict:
    if not root.resolve().is_relative_to(Path("runs5").resolve()):
        raise ValueError("local bundle only")
    root.mkdir(parents=True,exist_ok=False)
    for name in FILES:
        target=root/name
        target.parent.mkdir(parents=True,exist_ok=True)
        if Path(name).is_symlink() or not Path(name).is_file():
            raise ValueError("invalid source")
        shutil.copyfile(name,target)
    write(root/PLAN,{k:v for k,v in PROFILES.items() if v.get("plan_only")})
    manifest=dict(schema=1,local_only=True,transfer=False,student_files=0,weights=0,
                  linux="NOT_RUN",training_examples=0,
                  files={name:checksum(root/name) for name in (*FILES,PLAN)})
    write(root/"manifest.json",manifest)
    return verify(root)


def verify(root: Path) -> dict:
    if root.is_symlink() or not root.resolve().is_relative_to(Path("runs5").resolve()):
        raise ValueError("local bundle only")
    found=set()
    for file in root.rglob("*"):
        if file.is_symlink():
            raise ValueError("no links")
        if file.is_file():
            found.add(file.relative_to(root).as_posix())
    if found!=set(FILES)|{"manifest.json",PLAN}:
        raise ValueError("bundle not allowlisted")
    manifest=json.loads((root/"manifest.json").read_bytes())
    if (manifest.get("schema")!=1 or manifest.get("local_only") is not True
            or manifest.get("transfer") is not False or manifest.get("weights")!=0
            or manifest.get("student_files")!=0 or manifest.get("training_examples")!=0):
        raise ValueError("bundle metadata")
    for name in FILES:
        if manifest["files"][name]!=checksum(root/name) or checksum(Path(name))!=checksum(root/name):
            raise ValueError("bundle revision")
    if (json.loads((root/PLAN).read_bytes())!={k:v for k,v in PROFILES.items() if v.get("plan_only")}
            or manifest["files"][PLAN]!=checksum(root/PLAN)):
        raise ValueError("bad plan")
    return manifest
