"""Local Streamlit entry point for tests that exercise file upload."""
from pathlib import Path
from shutil import copyfile

import pytest


@pytest.fixture
def isolated_app(tmp_path: Path) -> str:
    source = Path(__file__).resolve().parents[1]/"app.py"
    return str(copyfile(source, tmp_path/"app.py"))
