"""Build and rehearse an offline fixture-only bundle. No cloud client."""
from __future__ import annotations
import argparse
import json
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
from tempfile import mkdtemp

from . import package57
from .peft57 import PROFILES,checksum
from .rehearsal5 import write
from .store59 import safe

LOCK="docs/coach-roadmap/v6/requirements-linux311.txt"
FILES=(*package57.FILES,LOCK,"tools/offline63.py")


def expected() -> dict:
    return dict(version="6.3",fixture_only=True,transfer=False,data=[],weights=[],spend=False,
                files={name:dict(bytes=safe(Path(name)).stat().st_size,sha256=checksum(Path(name)),transfer=False)
                       for name in FILES},
                presets={k:v for k,v in PROFILES.items() if v.get("plan_only")})


def checked(path: Path) -> Path:
    root=safe(path)
    if not root.is_relative_to(Path("runs5").resolve()) or root.name!="fixture bundle":
        raise ValueError("use isolated local bundle")
    return root


def verify(path: Path) -> dict:
    root=checked(path)
    report=expected()
    files=report["files"]
    allowed=set(files)|{"manifest.json"}
    folders={p.as_posix() for name in allowed for p in Path(name).parents if p!=Path(".")}
    for entry in root.rglob("*"):
        name=safe(entry).relative_to(root).as_posix()
        if name not in (folders if entry.is_dir() else allowed):
            raise ValueError("unexpected file")
    meta=root/"manifest.json"
    if (meta.stat().st_size>64*1024 or json.loads(meta.read_bytes())!=report
            or any((root/k).stat().st_size!=v["bytes"] or checksum(root/k)!=v["sha256"] for k,v in files.items())):
        raise ValueError("bundle integrity")
    if shutil.disk_usage(root).free<2**30+sum(f["bytes"] for f in files.values()):
        raise OSError("insufficient space")
    return report


def build(root: Path) -> dict:
    target=checked(root)
    report=expected()
    target.mkdir(parents=True)
    for name in FILES:
        dest=target/name
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(name,dest)
    write(target/"manifest.json",report)
    return verify(target)


def equivalent_scores(a: list[float],b: list[float],cross_platform: bool) -> bool:
    # Only the two dev loss scalars may round differently. Tensor hashes stay exact.
    return len(a)==len(b)==2 and all(math.isfinite(x) and math.isfinite(y) and
            math.isclose(x,y,abs_tol=1e-6 if cross_platform else 0.,rel_tol=0.) for x,y in zip(a,b))


def rehearse(root: Path,linux: bool=False) -> dict:
    verify(root)
    py=Path(".ml5/venv/Scripts/python.exe" if os.name=="nt" else ".ml5/venv/bin/python").absolute()
    work=root.parent/"isolated worker"
    shutil.copytree(root,work)
    env={k:v for k,v in os.environ.items() if k.upper() in {"PATH","SYSTEMROOT","TMP","TEMP","COMSPEC","WINDIR","LOCALAPPDATA","USERPROFILE","HOME","LANG","LD_LIBRARY_PATH"}}
    env.update(USER="offline-worker",TORCHINDUCTOR_CACHE_DIR=str(work.absolute()/"torch-cache"),HF_HOME=str(work.absolute()/"empty cache"),HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
               HF_HUB_DISABLE_TELEMETRY="1",CUDA_VISIBLE_DEVICES="-1",PYTHONDONTWRITEBYTECODE="1",PYTHONNOUSERSITE="1")
    image=None
    if linux:
        # Reject remote contexts and avoid implicit pulls or ambient GPU options.
        context=subprocess.check_output(["docker","context","inspect","--format",
            "{{.Endpoints.docker.Host}}"],text=True).strip()
        if os.environ.get("DOCKER_HOST") or context not in {"npipe:////./pipe/dockerDesktopLinuxEngine",
                "npipe:////./pipe/docker_engine","unix:///var/run/docker.sock"}:
            raise PermissionError("local Docker engine required")
        image=subprocess.check_output(["docker","image","inspect","dawlocal-fixture:cpu63",
                    "--format","{{.Id}}"],text=True).strip()
        mount="type=bind,source="+str(safe(work))+",target=/job"
        cmd=["docker","run","--pull=never","--rm","--network=none","--cpus=2","--memory=5g",
             "--cap-drop=ALL","--security-opt=no-new-privileges","--mount",mount,image]
        with (root.parent/"worker.log").open("xb") as log:
            subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=650)
    else:
        with (root.parent/"worker.log").open("xb") as log:
            subprocess.run([str(py),"-m","tools.offline63"],cwd=work,env=env,stdout=log,
                           stderr=subprocess.STDOUT,check=True,timeout=650)
    source,=list((work/"runs5/rehearsals").glob("cpu-*"))
    proof=json.loads((source/"verified.json").read_bytes())
    if proof["status"]!="PASS" or proof["config"]["deployable"] or proof["config"]["device"]!="cpu":
        raise ValueError("bad control proof")
    # Transfer simulation on this machine. Recreate the base and reload in a fresh process.
    target=Path(mkdtemp(prefix="return63-",dir=Path("runs5/rehearsals").resolve()))
    shutil.copyfile(source/"manifest.json",target/"manifest.json")
    (target/"resume").mkdir()
    for name in ("step.json","fixture-only.safetensors","state.safetensors"):
        src=source/"resume"/name
        dst=target/"resume"/name
        shutil.copyfile(src,dst)
        if checksum(src)!=checksum(dst):
            raise ValueError("transfer checksum")
    with (root.parent/"return.log").open("xb") as log:
        subprocess.run([str(py),"-m","tools.rehearsal5","--device","cpu","--stage","reload","--folder",str(target)],
                       env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=150)
    reload=json.loads((target/"reload/step.json").read_bytes())
    trained=json.loads((source/"resume/step.json").read_bytes())
    if (reload["adapter_sha256"]!=proof["adapter"] or reload["base_hash"]!=trained["base_hash"]
            or reload["rollback"]!=reload["baseline"]
            or not equivalent_scores(reload["final"],proof["final"],linux)
            or not equivalent_scores(reload["rollback"],proof["baseline"],linux)):
        raise ValueError("return reload mismatch")
    verify(root)
    return dict(host="Linux" if linux else platform.system(),image=image,base_hash=trained["base_hash"],adapter=proof["adapter"],return_folder=target.name,rollback=True,
                offline=True,fixture_only=True,linux=linux or platform.system()=="Linux",gpu24=False)


def main() -> None:
    p=argparse.ArgumentParser()
    p.add_argument("command",choices=("build","verify","rehearse","linux"))
    p.add_argument("--bundle",type=Path)
    args=p.parse_args()
    if args.command=="verify":
        if not args.bundle:
            raise ValueError("bundle path required")
        print(json.dumps(verify(args.bundle)))
        return
    Path("runs5/rehearsals").mkdir(exist_ok=True,parents=True)
    out=Path(mkdtemp(prefix="portable63-",dir="runs5"))
    print(out,flush=True)
    root=out/"fixture bundle"
    report=build(root)
    if args.command in ("linux","rehearse"):
        report=rehearse(root,args.command=="linux")
        write(out/"proof.json",report)
    print(json.dumps(report))


if __name__=="__main__":
    main()
