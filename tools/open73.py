"""Open author-labelled development panel only. Never use as a training batch."""
from pathlib import Path
from hashlib import sha256
import json
import os
from coach import knowledge as kb
from tools.open67 import evaluate as score

def cases()->list[tuple[str,str]]:
    data=Path(__file__).with_suffix(".tsv").read_bytes().replace(b"\r\n",b"\n")
    if sha256(data).hexdigest()!="36339128058298b86fc5070d47734df0167b07eec49324b8bb41b23f77c89036":
        raise ValueError("open bank changed")
    return [(sid,q) for line in data.decode().splitlines() for sid,*qs in [line.split("|")] for q in qs]


def evaluate(daw:str)->dict:
    return score(daw,cases())


if __name__=="__main__":
    kb.build()
    reports=[evaluate(d) for d in ("","FL Studio")]
    with (Path(os.environ["DAW_RUN"])/"open73.json").open("x",encoding="utf8") as f:
        json.dump(reports,f)
    for report in reports:
        print({k:v for k,v in report.items() if k not in ("misses","errors")},len(report["errors"]))
    if not all(r["passed"] for r in reports):
        raise SystemExit(2)
