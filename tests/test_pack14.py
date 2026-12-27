"""PC kit content boundary, no owner data necessary."""
from pathlib import Path

import pytest
from release_windows import check_pc14


@pytest.mark.parametrize("path",["TASKS.md","docs/v14/exam.sha256","docs/v12/errors.json","tools/eval14.py",
                                 "tools/live14.py","coach/session.sqlite3","api/private.pem","api/personal.log"])
def test_no_internal_data(path):
    with pytest.raises(ValueError):
        check_pc14(path,b"nothing")


def test_token_pattern_in_public_asset():
    with pytest.raises(ValueError):
        check_pc14("frontend/dist/assets/index-a.js",b"AIza"+b"x"*35)
    check_pc14("api/main.py",Path("api/main.py").read_bytes())
