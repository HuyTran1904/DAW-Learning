from pathlib import Path
import pytest
from tools.pilot39 import prepare, summarize, read, write, COLUMNS, EXPERT


def test_pilot_is_blank_and_requires_independent_votes(tmp_path: Path) -> None:
    folder=tmp_path/"forms"
    prepare(folder)
    assert summarize(folder)["status"]=="NOT_RUN"
    with pytest.raises(FileExistsError):
        prepare(folder)
    (folder/"test.mid").write_bytes(b"fixture")
    def update(name: str, fields: list[str], **changes: str) -> None:
        path=folder/(name+".csv")
        rows=read(path,fields)
        rows[0].update(changes)
        path.rename(folder/(name+str(len(list(folder.iterdir())))+".old"))
        write(path,fields,rows)
    update("rights",COLUMNS,permission="yes",active="yes",consent="yes",source="test",style="trap",
           goal="timing",revision="1",level="basic",file_a="test.mid")
    assert summarize(folder)["missing"]==5
    for role in ("producer","teacher"):
        update(role,EXPERT,focus="yes",evidence="yes",feasible="yes",useful="yes",serious_error="unsure")
    assert summarize(folder)["missing"]==5
    update("producer",EXPERT,serious_error="no")
    update("teacher",EXPERT,serious_error="yes")
    assert summarize(folder)["disagreements"]==1
    assert summarize(folder)["critical_flags"]==1
    update("rights",COLUMNS,active="no")
    assert summarize(folder)["eligible"]==0
