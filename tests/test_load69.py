from pathlib import Path
from tools.load59 import exercise


def test_actual_rows_and_recovery(tmp_path:Path)->None:
    r=exercise(tmp_path/"load",2010)
    assert r["first_rows"]==2000 and r["resumed_rows"]==10
    assert r["rows_per_s"]==r["rows"]/r["elapsed"]
    assert r["resumed_per_s"]==10/r["resume_seconds"]
    assert r["full_seconds"]>r["elapsed"] and r["restored"] and r["tamper_blocked"] and r["disk_full_blocked"]
