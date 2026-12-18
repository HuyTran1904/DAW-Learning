"""Run local browser exercises against an isolated copy of app.py."""
import argparse
from datetime import datetime
from pathlib import Path
import os
import shutil
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from coach.abx_history import history
from coach.first_session import save_session
from coach.restore import restore
from coach.settings_ui import checked_backup
from coach.weekly import LOCAL_ZONE, assigned
from coach.weekly_goals import Targets, review


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--capture", choices=("before","after"))
    mode.add_argument("--questions", action="store_true", help="Verify Vietnamese first actions in Edge")
    mode.add_argument("--zoom", action="store_true", help="Use a fresh browser profile at 200 percent zoom")
    mode.add_argument("--long", action="store_true", help="Check full and selected audio playback")
    mode.add_argument("--weekly", action="store_true", help="Run weekly goals instead of ABX")
    mode.add_argument("--full", action="store_true", help="Run all studio pages and a temporary export folder")
    parser.add_argument("--ollama", action="store_true", help="Include the local qwen2.5:0.5b checks with --full")
    args = parser.parse_args()
    weekly = args.weekly
    with TemporaryDirectory(prefix="coach-browser-app-") as folder:
        root = Path(folder)
        page = root/"app.py"
        shutil.copyfile(ROOT/"app.py", page)
        (root/".streamlit").mkdir()
        shutil.copyfile(ROOT/".streamlit/config.toml", root/".streamlit/config.toml")
        exports = root/"exports"
        exports.mkdir()
        if weekly:
            save_session(root/"practice.sqlite3", {"target": "piano_triads"})
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = str(sock.getsockname()[1])
        env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONUTF8="1", COACH_PORT=port,
                   COACH_ONLY_WEEKLY=str(int(weekly)), COACH_LONG=str(int(args.long or args.zoom)), COACH_ZOOM=str(int(args.zoom)),
                   COACH_ONLY_REFERENCE=str(int(not args.full)), COACH_ONLY_POCKET="0", COACH_TEST_ABX_HISTORY="1",
                   COACH_TEST_EXPORTS=str(int(args.full)), COACH_EXPORT_DIR=str(exports) if args.full else "",
                   COACH_TEST_MODEL="qwen2.5:0.5b" if args.full and args.ollama else "",
                   COACH_CAPTURE=args.capture or "", STREAMLIT_BROWSER_GATHER_USAGE_STATS="false")
        env["COACH_QUESTIONS"] = ""
        if args.questions:
            import json
            from tests.test_goal_questions import CASES
            env["COACH_QUESTIONS"] = json.dumps(CASES, ensure_ascii=False)
        server = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", str(page), "--server.headless=true",
             "--server.address=127.0.0.1", "--server.port="+port],
            cwd=root, env=env, stdout=subprocess.DEVNULL)
        try:
            subprocess.run(["node", str(ROOT/"tests/browser_audio_smoke.cjs")],
                           env=env, cwd=ROOT, timeout=720 if args.full or args.long or args.zoom else 120, check=True)
        finally:
            if os.name == "nt" and server.poll() is None:
                # A venv launcher can own a second Python process with the temporary cwd.
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(server.pid)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                server.terminate()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
        if args.capture or args.questions:
            return
        db = root/"practice.sqlite3"
        payload, counts = checked_backup(db)
        backup, restored = root/"snapshot.db", root/"restored.db"
        backup.write_bytes(payload)
        restore(backup, restored)
        if args.long or args.zoom:
            import json
            from coach.history import versions
            row, = versions(restored, "Long test")
            metrics = json.loads(row["metrics"])
            assert metrics["Source start (s)"] == 290 and metrics["Duration (s)"] == 10
            print("Original timeline preserved after restore.")
            return
        if args.full:
            assert checked_backup(restored)[1] == counts
            print("Full browser exercise and restored inventory passed.")
            return
        if weekly:
            today = datetime.now(LOCAL_ZONE).date()
            row = review(db, today, today)
            assert counts["Tuần có chỉ tiêu"] == 1 and row.target == Targets(90, 3, 1)
            assert [m.recorded for m in row.measures] == [30, 1, 1]
            assert review(restored, today, today) == row
            assert assigned(restored, today) == assigned(db, today) == {"pulse": 5}
            print("Weekly targets and journal verified before and after restore.")
            return
        rows = history(db)
        assert counts["Phiên ABX"] == 1 and len(rows) == 1 and rows[0].origin == "player"
        assert rows[0].session.score == 4 and rows[0].session.matched == "1"
        assert rows[0].session.cue[:3] == (0., .5, .5)
        assert history(restored) == rows
        print("One saved session verified before and after restore.")


if __name__ == "__main__":
    main()
