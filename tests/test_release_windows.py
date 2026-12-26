from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import pytest

from release_windows import FIXED, ROOT, build, locked_wheels, preview_files


def test_preview_rejects_private_files_in_build(tmp_path: Path) -> None:
    assets = tmp_path / "frontend/dist/assets"
    assets.mkdir(parents=True)
    for name in ("start-v2.cmd", "requirements-v2.txt", "requirements-v2-win311.lock",
                 "frontend/dist/index.html", "frontend/src/models.ts", "frontend/THIRD_PARTY.txt"):
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.touch()
    for name in ("index-demo.js", "index-demo.css", "be-vietnam-pro-demo.woff2"):
        (assets / name).touch()
    assert assets / "index-demo.js" in preview_files(tmp_path)
    for chunk in ("Arranger", "arrange10", "partsWorker", "SelfStudy", "SoundLab", "GuideLab", "vendor"):
        path=assets / f"{chunk}-12345678.js"
        path.touch()
        assert path in preview_files(tmp_path)
    (assets / "private.wav").touch()
    with pytest.raises(ValueError, match="Unexpected frontend asset"):
        preview_files(tmp_path)


def test_kit_is_reproducible_and_excludes_private_data(tmp_path: Path) -> None:
    for name in FIXED:
        file = tmp_path/name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.touch()
    (tmp_path/"pyproject.toml").write_text('[project]\nversion="1.2.3"')
    (tmp_path/"requirements-win311.lock").write_text("A_b==2\n")
    wheel = tmp_path/"a_b-2-py3-none-any.whl"
    wheel.write_bytes(b"demo")
    for name in ("practice.sqlite3", "coach/private.wav", "tests/session.csv", "tests/test_unreviewed.py", "docs/personal.md", ".env"):
        (tmp_path/name).write_bytes(b"private")
    kit = build(tmp_path, tmp_path, tmp_path/"out")
    expected = kit.read_bytes()
    assert build(tmp_path, tmp_path, kit.parent).read_bytes() == expected
    assert kit.with_suffix(".zip.sha256").read_text().split()[0] == sha256(expected).hexdigest()
    with ZipFile(kit) as archive:
        prefix = kit.stem+"/"
        assert set(archive.namelist()) == {prefix+item for item in (*FIXED, "offline.lock", "wheels/"+wheel.name)}
        assert archive.read(prefix+"offline.lock").decode() == f"a-b==2 --hash=sha256:{sha256(b'demo').hexdigest()}\n"


@pytest.mark.parametrize("tag", ["cp311-cp310-win_amd64", "cp312-cp312-win_amd64", "cp311-cp311-linux_x86_64"])
def test_reject_incompatible_missing_and_duplicate_wheels(tmp_path: Path, tag: str) -> None:
    lock = tmp_path/"requirements.lock"
    lock.write_text("demo==1")
    with pytest.raises(ValueError, match="Missing wheels"):
        locked_wheels(lock, tmp_path)
    (tmp_path/f"demo-1-{tag}.whl").touch()
    with pytest.raises(ValueError, match="Check Windows"):
        locked_wheels(lock, tmp_path)
    good = tmp_path/"good"
    good.mkdir()
    (good/"demo-1-cp39-abi3-win_amd64.whl").touch()
    assert len(locked_wheels(lock, good)[1]) == 1
    (good/"demo-1-py3-none-any.whl").touch()
    with pytest.raises(ValueError, match="Check Windows"):
        locked_wheels(lock, good)


def test_runtime_catalog_and_installer_are_included_once() -> None:
    from release_windows import COURSE_FILES, sources

    files = [p.relative_to(ROOT).as_posix() for p in sources(ROOT)]
    assert len(files) == len(set(files))
    assert not set(files).intersection(COURSE_FILES)
    assert {"coach/references.tsv", "coach/coach_notes.json", "coach/studio_exercises.json",
            "coach/practice_cards.json", "tests/test_install.py"} <= set(files)
    assert "tests/conftest.py" in files
    assert "tests/test_backup10.py" in COURSE_FILES
    assert "tests/test_backup10.py" not in files


def test_studio_css_uses_local_fonts() -> None:
    for name in ("player.css", "studio.css"):
        css = (ROOT/"coach"/"assets"/name).read_text(encoding="utf-8")
        assert "@import" not in css and "https://" not in css
