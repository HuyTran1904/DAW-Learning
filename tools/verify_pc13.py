"""Check every desktop Playwright ID against its own listing from the same build."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


def read(path: Path) -> str:
    raw=path.read_bytes()
    return raw.decode("utf16" if raw.startswith(b"\xff\xfe") else "utf-8-sig")


def compare(listing:str,log:str) -> dict:
    pattern=r"([\w.-]+\.spec\.ts:\d+:\d+ › .+)"
    def normalize(label:str) -> str:
        # The CLI listing omits tags declared via {tag:...}, while runtime shows them.
        return label.strip().removesuffix(" @pc")
    expected=Counter(normalize(item) for item in re.findall(r"^  "+pattern+r"$",listing,re.M))
    actual=Counter(normalize(item) for item in re.findall(
        r"^  ok\s+\d+\s+e2e[\\/]" +pattern+r" \([^)]+\)\s*$",log,re.M))
    total=re.search(r"Total: (\d+) tests in (\d+) files",listing)
    passed=re.search(r"^  (\d+) passed\b",log,re.M)
    files=len({label.split(":")[0] for label in expected})
    if not total:
        raise ValueError("missing Playwright listing")
    other={name:sum(map(int,re.findall(r"^  (\d+) "+name+r"\b",log,re.M)))
           for name in ("failed","skipped","flaky","did not run","interrupted")}
    retries=len(re.findall(r"\(retry #\d+\)|Retry #\d+",log))
    valid=(expected==actual and max(expected.values(),default=0)==1 and
           files==int(total[2]) and passed and int(passed[1])==int(total[1])==len(actual)
           and not any(other.values()) and not retries)
    return dict(status="PASS" if valid else "FAIL",project="msedge",workers=1,files=files,
                listed=int(total[1]),unique=len(expected),passed=sum(actual.values()),
                missing=list((expected-actual).elements()),unexpected=list((actual-expected).elements()),
                retries=retries,**other)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    args=parser.parse_args()
    root=args.directory
    result=compare(read(root/"list.out"),read(root/"edge.out"))
    result.update(log_sha256=hashlib.sha256((root/"edge.out").read_bytes()).hexdigest(),
                  images=sum(1 for _ in (root/"results").rglob("*.png")))
    (root/"coverage.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),"utf8")
    print({k:v for k,v in result.items() if not isinstance(v,list)})
    raise SystemExit(int(result["status"]!="PASS"))
