"""Local review, audit or rights-gated export. Never create permissions."""
from contextlib import closing
import argparse
import json
import os
from pathlib import Path
import sqlite3
from .store59 import connect,safe,NAME,data
from .review61 import page,import_ballots
from .freeze61 import assess,freeze
from .warehouse59 import ROOT


def main() -> int:
    p=argparse.ArgumentParser()
    p.add_argument("command",choices=["page","audit","import","freeze"])
    p.add_argument("--batch",default="ballots")
    args=p.parse_args()
    if not NAME.fullmatch(args.batch):
        raise ValueError("bad batch")
    out=Path(os.environ["DAW_RUN"])
    path=safe(ROOT/"editorial.sqlite3")
    if not path.is_file():
        raise FileNotFoundError
    with closing(connect(path)) as db:
        if args.command=="page":
            report={"count":page(db,out/"review.html"),"status":"PENDING"}
        elif args.command=="import":
            report=import_ballots(db,safe(ROOT/(args.batch+".jsonl")),out/"ballots")
        elif args.command=="freeze":
            report=freeze(db,ROOT/"proofs",out/"local")
        else:
            report=assess(db,ROOT/"proofs")[0]
        (out/"gate.json").write_bytes(data(report))
        print(json.dumps(report,ensure_ascii=False))
        return 2 if report.get("status")=="BLOCKED" else 0


if __name__=="__main__":
    try:
        raise SystemExit(main())
    except (ValueError,KeyError,TypeError,sqlite3.Error,OSError) as e:
        print(type(e).__name__)
        raise SystemExit(1)
