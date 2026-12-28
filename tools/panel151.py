"""Export two independent offline forms. Only the private key names the methods."""
import argparse
import json
from pathlib import Path
import secrets

from tools import panel14

VERSIONS=("15.0","15.0.1")
FORMAT="paired-studio-v2"


def export(folder:Path,seed:int|None=None) -> None:
    rows=[json.loads((folder.parent/(version+".json")).read_bytes()) for version in VERSIONS]
    if any(len(group)!=36 or any("15.0" in answer for _,_,answer in group) for group in rows):
        raise ValueError("unblinded / count")
    panel14.export(folder,*rows,versions=VERSIONS,fmt=FORMAT,
                   seed=secrets.randbits(64) if seed is None else seed)


def grade(folder:Path) -> dict:
    return panel14.grade(folder,versions=VERSIONS,fmt=FORMAT)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["export","grade"])
    parser.add_argument("folder",type=Path)
    parser.add_argument("--seed",type=int)
    args=parser.parse_args()
    if args.action=="export":
        export(args.folder,args.seed)
    else:
        print(json.dumps(grade(args.folder)))
