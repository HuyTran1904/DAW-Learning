"""Local operator only. Require external proof for one specific pending request."""
from hashlib import sha256
from pathlib import Path
import argparse
import os
import re
from coach.budget11 import Budget


def confirm(db: Path, uid: str, document: Path) -> bool:
    if not db.with_name(db.name+".coach11.sqlite3").is_file():
        raise ValueError("missing ledger")
    if not re.fullmatch(r"[0-9a-f-]{36}",uid) or not 0 < document.stat().st_size <= 2_000_000:
        raise ValueError("reference")
    return Budget(db).clear(uid,"no_charge",sha256(document.read_bytes()).hexdigest())


def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("request_id")
    parser.add_argument("--proof",required=True,type=Path)
    parser.add_argument("--confirmed-no-charge",required=True,action="store_true")
    args=parser.parse_args()
    db=Path(os.getenv("DAW_LIBRARY",".local-grading/v2/preview.sqlite3")).resolve()
    return 0 if confirm(db,args.request_id,args.proof) else 1


if __name__=="__main__":
    raise SystemExit(main())
