"""Start only on 127.0.0.1, with an isolated library by default."""
from pathlib import Path
import os
from tempfile import TemporaryDirectory
import sys

import uvicorn

from .main import create_app


def run(path: Path, port: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    uvicorn.run(create_app(path), host="127.0.0.1", port=port, access_log=False)


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        with TemporaryDirectory(prefix="daw-e2e-") as root:
            run(Path(root) / "test.sqlite3", 4173)
    else:
        run(Path(os.getenv("DAW_LIBRARY", ".local-grading/v2/preview.sqlite3")).resolve(), 8765)
