"""Build the local Windows kit from reviewed source paths and locked binary wheels."""
from argparse import ArgumentParser
from hashlib import file_digest,sha256
import json
from pathlib import Path
import tomllib
import re
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from packaging.tags import compatible_tags, cpython_tags
from packaging.utils import canonicalize_name, parse_wheel_filename
from packaging.version import Version

ROOT = Path(__file__).resolve().parent
# Ship only offline-compatible checks and their public fixtures. Developer tools,
# unreviewed tests and API-only contracts stay in the full source job.
OFFLINE_TESTS = """
abx_history accuracy_studio acoustic_lab acoustics35 alignment analyzer_questions
arrangement_audio35 assessments audio aural_examples35 bass_pitch beat_lab cadence_lab card_labels35
collect collect_sections35 concept_index35 curriculum daily_practice daily_sessions delivery
diagnostic ear_harmony ear_mixing ear_practice ear_rhythm ear_round ear_training everyday35 exports
first_pilot first_session fl_editing35 fl_listening35 fl_mix_listening35 fl_rhythm_listening35
fl_vocal_listening35 goal_questions grade_cases grading_reviews groove_drill groove_review harmony
harmony_listening35 history hybrid35 imitation install instrument_sources35 intent_checks kb_review
keyboard_practice keyboard_touch lab_ui learner_report learning_path learning_release lesson_checks
lesson_meter lesson_minutes lesson_requests35 lesson_resources lesson_search listening74 long_audio
mentor mentor_day midi_context midi_listening35 midi_reference mix_example35 mixing35 model_check
mono_check month_review monthly music35 music_terms35 natural_requests35 planner platform35 pocket
practical_followup priorities pulse_grid question_eval quiz_schedule quoted_lesson35 record_intent35
recording_intent35 reference reference_windows release_windows restore retrieval_eval
review_calendar sound_checks sources35 spoken_terms35 starter_project stem_loop stems studio_review
studio_search study_week symbol_check35 synth_lab teaching_goals35 tutor upgrade35 v2_baseline
version_analysis version_notes version_pair vocal_comp weekly_goals workspace_views
""".split()
PUBLIC_BANKS = """
arrange audacity aural basics beginner beginnermusic composition contextwords contrast counterpoint
directions everyday fab genre goals harmoniclistening harmony harmonytasks hearform hearing import
listening live mastering microphone midiactions miditools notation openstudio paraphrases
phraselength productionpractice recalled relations session studio studiolistening studiorequests
terms vocal wording workflows
""".split()
FIXED = (
    "app.py", "launch_exports.py", "restore_library.py", "release_windows.py",
    "install.cmd", "start.cmd", "start-exports.cmd", "restore.cmd", ".streamlit/config.toml",
    "requirements-win311.lock", "pyproject.toml", "README.md",
    "docs/ACCURACY_CHECKS.md", "docs/AUDIO_ANALYSIS_SPEC.md", "docs/CURRICULUM_SPEC.md",
    "docs/ARCHITECTURE.md", "docs/GRADING.md", "docs/FIRST_SESSION_PILOT.md", "docs/TESTING.md",
    "coach/grading_sources.tsv", "coach/lesson_checks.tsv", "coach/lesson_guides.tsv",
    "coach/lesson_resources.tsv", "coach/lesson_terms.tsv", "coach/assets/player.css",
    "coach/assets/studio.css", "coach/assets/abx.js", "coach/assets/abx_bridge/index.html",
    "coach/references.tsv", "coach/practice_cards.json", "coach/coach_notes.json",
    "coach/studio_exercises.json", "coach/study_groups.json", "coach/labs37.tsv",
    *(f"tests/test_{name}.py" for name in OFFLINE_TESTS),
    *(f"tests/teaching_{name}35.tsv" for name in PUBLIC_BANKS),
    "tests/fl_editing35.tsv", "tests/conftest.py",
    "tests/browser_audio_smoke.cjs", "tests/retrieval_queries.csv", "tests/analyzer_queries.csv",
)


def sources(root: Path) -> list[Path]:
    paths = [root / name for name in FIXED]
    for pattern in ("coach/*.py", "coach/ui/*.py"):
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


COURSE_FILES = (
    "coach/selflinks.tsv", "coach/selfmodules.tsv", "coach/selfstudy.tsv",
    "tests/study_fixtures.py", "tests/test_song38.py",
    "tests/test_backup10.py", "tests/test_classroom.py", "tests/test_classroom_daily.py",
    "tests/test_classroom_rewards.py", "tests/test_classroom_starter.py", "tests/test_question_routing35.py",
)
CHUNKS = "index|vendor|SelfStudy|flGuides|GuideLab|SoundLab|sound10|Arranger|arrange10|partsWorker"


def preview_files(root: Path) -> list[Path]:
    files = [root / name for name in ("start-v2.cmd", "requirements-v2.txt", "requirements-v2-win311.lock",
                                     "frontend/dist/index.html", "frontend/src/models.ts")]
    files.append(root/"frontend/THIRD_PARTY.txt")
    files.extend(sorted((root/"api").glob("*.py")))
    files.extend(sorted((root/"docs/v2").glob("*.md")))
    if (root/"api/selfstudy.py").is_file():
        files.extend(root / name for name in COURSE_FILES)
        if (root/"coach/gemini11.py").is_file():
            files.append(root/"tools/live11.py")
            if (root/"coach/graph12.py").is_file():
                files.append(root/"tools/reconcile12.py")
                if (root/"api/memory13.py").is_file():
                    # Ship PC help, not campaign runners, blinded forms or answer keys.
                    files.extend(root/"docs/v13"/name for name in (
                        "SETUP-WINDOWS.md","ARCHITECTURE.md","MEMORY.md","ROLLBACK.md",
                        "TEST-RESULTS.md","LIVE-GEMINI.md","EVAL.md","PROGRESS.md","RELEASE.md",
                    ))
                files.extend(root/"docs/v12"/name for name in (
                    "SETUP-WINDOWS.md", "TEST-RESULTS.md", "EVAL.md", "PROGRESS.md",
                    "LIVE-GEMINI.md", "ARCHITECTURE.md", "ROLLBACK.md", "results.json",
                    "first.json", "errors.json", "confirmed-results.json",
                ))
            files.extend(root/"docs/v11"/name for name in (
                "SETUP-WINDOWS.md", "TEST-RESULTS.md", "EVAL.md", "PROGRESS.md",
                "baseline.json", "offline.json",
            ))
        files.extend(root / "docs/v10" / name for name in
                     ("MIGRATION.md", "SOUND_LIBRARY.md", "AUDIO_ASSETS.tsv", "ACCEPTANCE.md"))
        ids = [line.split("\t")[0] for line in (root/"coach/selfstudy.tsv").read_text(
            encoding="utf8").splitlines() if line and not line.startswith("#")]
        if (len(ids) != 350 or len(set(ids)) != 350 or
                any(not re.fullmatch(r"[ZFPIAR]0[1-8]\.(?:0[1-9]|10)", key) for key in ids)):
            raise ValueError("Invalid curriculum IDs")
        files.extend(root/"coach/depth91"/(key+".json") for key in sorted(ids))
    assets = sorted((root/"frontend/dist/assets").glob("*"))
    if not {".woff2", ".js", ".css"} <= {file.suffix for file in assets}:
        raise ValueError("Build frontend first")
    for file in assets:
        if not re.fullmatch(rf"(?:(?:{CHUNKS})-[\w-]+\.(?:css|js)|be-vietnam-pro-[\w-]+\.woff2?)",file.name):
            raise ValueError("Unexpected frontend asset")
    for file in files+assets:
        if not file.is_file() or file.resolve()!=file.absolute():
            raise ValueError("Missing or redirected preview file")
    return files + assets


PC_HELP = ("SETUP-WINDOWS.md","ARCHITECTURE.md","PRIVACY.md","ROLLBACK.md","RELEASE.md")


def check_pc14(path: str, data: bytes) -> None:
    if (path=="TASKS.md" or path.startswith(("docs/v11/","docs/v12/","docs/v13/","tools/"))
            or path.startswith(("docs/v14/","docs/v15/")) and path[9:] not in PC_HELP
            or re.search(r"(?i)(?:^|/)(?:\.env|private\.json|.*\.(?:pem|key|db|log|bak|sqlite3?|mid|wav|flp))$",path)
            or re.search(rb"AIza[\w-]{35}|-----BEGIN (?:RSA )?PRIVATE KEY-----",data)):
        raise ValueError("Restricted PC kit content")


def build(root: Path, folder: Path, destination: Path, *, preview: Path | None = None) -> Path:
    source_files = sources(root)
    pins, wheels = locked_wheels(root/"requirements-win311.lock", folder)
    version = Version(tomllib.loads((root/"pyproject.toml").read_text(encoding="utf-8"))["project"]["version"])
    name = f"DAW-Learning-{version}-win64"
    pc14=preview is not None and (root/"api/inspect14.py").is_file()
    pc15=pc14 and (root/"api/teacher15.py").is_file()
    if preview is not None:
        source_files += preview_files(root)
        if pc14:
            source_files=[f for f in source_files if f.relative_to(root).as_posix()!="TASKS.md"
                          and not f.relative_to(root).as_posix().startswith(("docs/v11/","docs/v12/","docs/v13/","tools/"))]
            source_files.extend(root/("docs/v15" if pc15 else "docs/v14")/doc for doc in PC_HELP)
        more_pins, extra = locked_wheels(root/"requirements-v2-win311.lock",preview)
        if {file.name for file in wheels}.intersection(file.name for file in extra):
            raise ValueError("Duplicate preview wheel")
        pins += more_pins
        wheels += extra
        name = "DAW-Learning-2-preview-win64"
    destination.mkdir(parents=True, exist_ok=True)
    output = destination/(name+".zip")
    with ZipFile(output, "w") as archive:
        def write(relative: str, data: bytes) -> None:
            entry = ZipInfo(f"{name}/{relative}")
            entry.compress_type = ZIP_STORED if relative.endswith(".whl") else ZIP_DEFLATED
            archive.writestr(entry, data)

        hashes={}
        for file in source_files:
            path=file.relative_to(root).as_posix()
            data=file.read_bytes()
            if pc14:
                if file.resolve()!=file.absolute() or path in hashes:
                    raise ValueError("Invalid PC kit path")
                check_pc14(path,data)
                hashes[path]=sha256(data).hexdigest()
            write(path,data)
        if pc14:
            write("pc15.json" if pc15 else "pc14.json",json.dumps(dict(version="15.0.1-pc" if pc15 else "14.0-pc-offline",sha256=hashes),
                                         sort_keys=True,indent=2).encode())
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
    parser.add_argument("--preview-wheels", type=Path, help="Include local React build and V2 wheels")
    args = parser.parse_args()
    print(build(ROOT, args.wheels, args.output, preview=args.preview_wheels))
