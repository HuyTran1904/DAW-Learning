"""Build the local Windows kit from reviewed source paths and locked binary wheels."""
from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
import tomllib
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from packaging.tags import compatible_tags, cpython_tags
from packaging.utils import canonicalize_name, parse_wheel_filename
from packaging.version import Version

ROOT = Path(__file__).resolve().parent
FIXED = (
    "app.py", "launch_exports.py", "restore_library.py", "release_windows.py",
    "install.cmd", "start.cmd", "start-exports.cmd", "restore.cmd", ".streamlit/config.toml",
    "requirements-win311.lock", "pyproject.toml", "README.md", "TASKS.md",
    "coach/grading_sources.tsv", "coach/lesson_checks.tsv", "coach/lesson_guides.tsv",
    "coach/lesson_resources.tsv", "coach/lesson_terms.tsv", "coach/assets/player.css",
    "coach/assets/studio.css", "coach/assets/abx.js", "coach/assets/abx_bridge/index.html",
    "tests/browser_audio_smoke.cjs", "tests/retrieval_queries.csv", "tests/analyzer_queries.csv",
)


def sources(root: Path) -> list[Path]:
    paths = [root / name for name in FIXED]
    for pattern in ("coach/*.py", "coach/ui/*.py", "tests/*.py", "docs/*.md"):
        paths.extend(root.glob(pattern))
    for path in paths:
        if not path.is_file() or path.resolve() != path.absolute():
            raise ValueError(f"Missing or redirected source: {path.name}")
    return sorted(paths)


def locked_wheels(lock: Path, folder: Path) -> tuple[bytes, list[Path]]:
    required: dict[str, Version] = {}
    for line in lock.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, version = line.strip().split("==")
        key = canonicalize_name(name, validate=True)
        if key in required:
            raise ValueError(f"Duplicate dependency: {key}")
        required[key] = Version(version)
    supported = set(cpython_tags((3, 11), abis=["cp311"], platforms=["win_amd64"]))
    supported.update(compatible_tags((3, 11), interpreter="cp311", platforms=["win_amd64"]))
    matched: dict[str, Path] = {}
    for path in folder.glob("*.whl"):
        key, version, _, tags = parse_wheel_filename(path.name)
        if required.get(key) != version:
            continue
        if not path.is_file() or path.is_symlink() or key in matched or tags.isdisjoint(supported):
            raise ValueError(f"Check Windows wheel: {path.name}")
        matched[key] = path
    if not required or required.keys() != matched.keys():
        raise ValueError(f"Missing wheels: {sorted(required.keys()-matched.keys())}")
    lines = []
    for key, version in required.items():
        with matched[key].open("rb") as source:
            digest = file_digest(source, "sha256").hexdigest()
        lines.append(f"{key}=={version} --hash=sha256:{digest}")
    return ("\n".join(lines)+"\n").encode(), sorted(matched.values())


def build(root: Path, folder: Path, destination: Path) -> Path:
    source_files = sources(root)
    pins, wheels = locked_wheels(root/"requirements-win311.lock", folder)
    version = Version(tomllib.loads((root/"pyproject.toml").read_text(encoding="utf-8"))["project"]["version"])
    name = f"DAW-Learning-{version}-win64"
    destination.mkdir(parents=True, exist_ok=True)
    output = destination/(name+".zip")
    with ZipFile(output, "w") as archive:
        def write(relative: str, data: bytes) -> None:
            entry = ZipInfo(f"{name}/{relative}")
            entry.compress_type = ZIP_STORED if relative.endswith(".whl") else ZIP_DEFLATED
            archive.writestr(entry, data)

        for file in source_files:
            write(file.relative_to(root).as_posix(), file.read_bytes())
        write("offline.lock", pins)
        for file in wheels:
            write(f"wheels/{file.name}", file.read_bytes())
    with output.open("rb") as stream:
        checksum = file_digest(stream, "sha256").hexdigest()
    output.with_suffix(".zip.sha256").write_text(f"{checksum}  {output.name}\n", encoding="ascii")
    return output


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--wheels", type=Path, default=ROOT/".local-grading"/"rc-wheels")
    parser.add_argument("--output", type=Path, default=ROOT/"dist")
    args = parser.parse_args()
    print(build(ROOT, args.wheels, args.output))
