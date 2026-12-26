import os
from pathlib import Path
import subprocess
import sys

if __name__=="__main__":
    source=Path(sys.argv[1]).resolve()
    if source.parent.parent!=Path(".local-grading/road40/6.1").resolve() or source.name!="review.html":
        raise ValueError("unexpected file")
    raise SystemExit(subprocess.run(["node","frontend/review61.cjs",str(source)],timeout=60).returncode)
