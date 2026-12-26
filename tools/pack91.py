"""Verify the offline lesson payload in a clean setuptools build, without a network."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(dir=root / ".local-grading") as stage:
        src = Path(stage)
        shutil.copyfile(root/"pyproject.toml",src/"pyproject.toml")
        shutil.copytree(root/"coach",src/"coach",ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        subprocess.run([sys.executable,"-c","from setuptools import setup; setup()",
                        "-q","build_py","--build-lib","output"],check=True,cwd=src)
        built = src/"output/coach"
        wanted = list((root/"coach/depth91").glob("*.json"))
        assert wanted and len(list((built/"depth91").glob("*.json")))==len(wanted)
        for item in [*wanted,*(root/"coach").glob("self*.tsv")]:
            assert item.read_bytes()==(built/item.relative_to(root/"coach")).read_bytes()
        print("setuptools build_py verified",len(wanted),"JSON plus source tables")
        if "--wheel" in sys.argv:
            # Build and install into scratch space. Never install into the active environment.
            subprocess.run([sys.executable,"-c","from setuptools import setup; setup()",
                            "-q","bdist_wheel"],check=True,cwd=src)
            wheel, = (src / "dist").glob("*.whl")
            target = src / "installed"
            subprocess.run([sys.executable,"-m","pip","install","--no-index","--no-deps",
                            "--target",str(target),str(wheel)],check=True,cwd=src)
            for item in [*wanted,*(root/"coach").glob("self*.tsv")]:
                assert item.read_bytes() == (target/item.relative_to(root)).read_bytes()
            # Run outside the checkout. Make sure importing the course uses the installed
            # payload even when a developer has a local editable checkout.
            env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(target),str(root)]))
            subprocess.run([sys.executable, "-c", """
from pathlib import Path
from api.depth91 import ROOT, ids, lesson
from api.selfstudy import catalog
assert ROOT.resolve() == (Path.cwd()/"coach/depth91").resolve()
assert len(ids()) == 350 and ids() == set(catalog())
assert all(lesson(key).id == key and catalog()[key].version == 91 for key in ids())
print("Installed wheel · 350 lessons and catalog verified")
"""],check=True,cwd=target,env=env)


if __name__=="__main__":
    main()
