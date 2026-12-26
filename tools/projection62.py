"""Emit only allowed text fields from the project's original drafts for a length audit."""
import os
from pathlib import Path
from .batch57 import project
from .editor60 import examples
from .editor57 import examples as legacy
from .store59 import data


if __name__=="__main__":
    out=Path(os.environ["DAW_RUN"])
    if out.resolve().parent!=Path(".local-grading/road40/6.2").resolve():
        raise ValueError("isolated run only")
    with (out/"projections.jsonl").open("xb") as f:
        for item in [*legacy(),*examples()]:
            if item.author!="Codex" or item.source_set!="original" or item.approved:
                raise PermissionError("only in-house original drafts")
            f.write(data(project(item))+b"\n")
