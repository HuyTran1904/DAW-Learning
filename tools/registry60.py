"""Metadata only. Index locator checks do not grant a right to train."""
from collections import Counter
from pathlib import Path
import json
import os
from urllib.parse import urlsplit,urldefrag
from coach import knowledge as kb
from .store59 import publish,safe

FLAGS=("store","quote","translate","derive","rag","embed","train","evaluate","transfer","release")
TERMS={
    "www.image-line.com":"https://www.image-line.com/disclaimer",
    "musictheory.pugetsound.edu":"https://musictheory.pugetsound.edu/mt21c/appendix-gfdl.html",
    "midi.org":"https://midi.org/terms-of-use/"
}


def sources(audit: Path) -> list[dict]:
    if safe(audit).parent.parent!=Path(".local-grading/road40/5.7").resolve() or audit.name!="sources.json":
        raise ValueError("use locator audit from isolated 5.7 run")
    records=json.loads(audit.read_bytes())
    info={r["key"]:r for r in records}
    catalog=kb.catalog()
    counts=Counter(r["id"] for r in catalog)
    output=[]
    for r in catalog:
        uid=kb.chapter_key(r["id"],r["section"],unique=counts[r["id"]]==1)
        item=info.get(uid,{})
        url=urldefrag(r["url"]).url
        current=item.get("url")==url and item.get("revision")==r.get("checksum")
        output.append(dict(id=uid,previous=None,payload=dict(
            author=r.get("author"),rights_holder=None,url=url,section=r["section"],version=r.get("checksum"),
            checked=item.get("seen"),terms=TERMS.get(urlsplit(url).netloc),
            previous_evidence=item.get("sha256"),locator=item.get("status") if current else "STALE",
            independent_review=False,entailment="NOT_RUN",permissions=dict.fromkeys(FLAGS,None))))
    if len(output)!=len(info) or len(info)!=len(records):
        raise ValueError("stale audit")
    output.append(dict(id="midi-smf-reference",previous=None,payload=dict(author="MIDI Association",rights_holder=None,
        url="https://midi.org/standard-midi-files",section="Standard MIDI Files",version=None,
        checked="2026-12-23",terms=TERMS["midi.org"],previous_evidence=None,locator="metadata_only",
        independent_review=False,entailment="NOT_RUN",permissions=dict.fromkeys(FLAGS,None))))
    return output


if __name__=="__main__":
    import sys
    rows=sources(Path(sys.argv[1]))
    meta=publish(Path(os.environ["DAW_RUN"])/"registry","sources",rows,source="locators-57")
    print(json.dumps(dict(rows=len(rows),digest=meta["digest"],training_grants=0,
                          status=Counter(r["payload"]["locator"] for r in rows))))
