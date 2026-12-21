"""Explicit public metadata refresh. Never run by the classroom."""
import csv
from email.utils import parsedate_to_datetime
import hashlib
from html.parser import HTMLParser
import json
import re
import tempfile
import time
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import requests

ROOT=Path(".local-grading/coach-3")
CAT=Path(__file__).with_name("references.tsv")
AGENT="DAWLearningReferenceCheck/3.0"
HOSTS={"www.animations.physics.unsw.edu.au","www.soundonsound.com","openmusictheory.github.io","doc.sccode.org","csound.com","newt.phys.unsw.edu.au",
       "developer.mozilla.org","docs.scipy.org","numpy.org","librosa.org","musictheory.pugetsound.edu",
       "www.ableton.com","www.allaboutjazz.com","splice.com","blog.soundtrap.com",
       "izotope.com","www.izotope.com","www.itu.int","www.fabfilter.com","www.shure.com",
       "learningmusic.ableton.com","www.image-line.com","www.w3.org","manual.audacityteam.org"}
MAX_BYTES=3_000_000


def seeds() -> list[dict]:
    with CAT.open(encoding="utf8") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def fetch(url: str, robot: bool=False) -> tuple[str,str]:
    parts=urlsplit(url)
    if parts.scheme!="https" or parts.netloc not in HOSTS or parts.query or parts.fragment:
        raise ValueError("outside allowlist")
    deadline=time.monotonic()+18
    with requests.get(url,headers={"User-Agent":AGENT},timeout=(4,6),allow_redirects=False,stream=True) as response:
        if response.status_code==429:
            raise ValueError("rate limit "+response.headers.get("Retry-After","unknown"))
        if robot and response.status_code==404:
            return "", ""
        if response.status_code!=200:
            raise ValueError("HTTP "+str(response.status_code))
        kind=response.headers.get("Content-Type","").split(";")[0]
        if kind not in ({"text/plain"} if robot else {"text/html","application/xhtml+xml"}):
            raise ValueError("type "+kind)
        data=bytearray()
        for block in response.iter_content(32768):
            if time.monotonic()>deadline or len(data)+len(block)>MAX_BYTES:
                raise ValueError("bounds")
            data.extend(block)
        return data.decode("utf8","replace"),hashlib.sha256(data).hexdigest()


def save(path: Path, data: object) -> None:
    path.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as handle:
        temp=Path(handle.name)
    try:
        temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")
        # A Windows scanner may briefly hold the prior checkpoint open.
        # Never unlink the prior report or hide a persistent access error.
        for attempt in range(5):
            try:
                temp.replace(path)
                break
            except PermissionError as exc:
                if getattr(exc,"winerror",None) not in {5,32,33} or attempt==4:
                    raise
                time.sleep(.05*2**attempt)
    finally:
        temp.unlink(missing_ok=True)


class PageText(HTMLParser):
    """Keep page text in memory only, including image labels in manuals."""
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str]=[]
        self.hidden=0

    def handle_starttag(self, tag: str, attrs: list[tuple[str,str | None]]) -> None:
        if tag in {"script","style","template","noscript"}:
            self.hidden+=1
        if not self.hidden and tag=="img":
            self.parts.append(dict(attrs).get("alt") or "")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script","style","template","noscript"}:
            self.hidden=max(0,self.hidden-1)

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self.parts.append(data)


def collect(root: Path=ROOT, resume: bool=False, *, candidates: list[dict] | None=None) -> dict:
    dest=root/"collection.json"
    log=json.loads(dest.read_text("utf8")) if dest.exists() else {}
    rules: dict[str,RobotFileParser]={}
    blocked=set()
    groups: dict[str,list[dict]]={}
    for row in seeds() if candidates is None else candidates:
        groups.setdefault(row["url"],[]).append(row)
    for url,group in groups.items():
        labels={item["locator"] for item in group}
        site=urlsplit(url).netloc
        prev=log.get(url,{})
        if (resume and prev.get("checksum") and prev.get("locator")
                and all(prev.get("locators",{}).get(label) for label in labels)):
            continue
        if any(v.get("retry_at",0)>time.time() and urlsplit(k).netloc==site for k,v in log.items()):
            blocked.add(site)
        if site in blocked:
            continue
        state={"retrieved_at":datetime.now(timezone.utc).isoformat(),"status":"pending"}
        try:
            if site not in rules:
                parser=RobotFileParser()
                parser.parse(fetch("https://"+site+"/robots.txt",True)[0].splitlines())
                rules[site]=parser
            parser=rules[site]
            if not parser.can_fetch(AGENT,url):
                raise ValueError("robots")
            rate=parser.request_rate(AGENT)
            time.sleep(max(1.2,parser.crawl_delay(AGENT) or 0,rate.seconds/rate.requests if rate else 0))
            raw,digest=fetch(url)
            title=re.search(r"<title[^>]*>(.*?)</title>",raw,re.I|re.S)
            if not title or re.search("captcha|access denied|just a moment",title[1],re.I):
                raise ValueError("unavailable")
            page=PageText()
            page.feed(raw)
            page.close()
            visible=" ".join(" ".join(page.parts).split()).casefold()
            hits={label:bool(label.strip()) and " ".join(label.split()).casefold() in visible
                  for label in sorted(labels)}
            state.update(checksum=digest,status="metadata",locator=all(hits.values()),locators=hits,
                         changed=prev.get("checksum",digest)!=digest or (prev.get("changed",False) and prev.get("checksum")==digest))
        except (requests.RequestException, ValueError) as exc:
            state.update(status="excluded",reason=type(exc).__name__ if isinstance(exc,requests.RequestException) else str(exc))
            if str(exc).startswith("rate limit"):
                retry=str(exc)[11:]
                try:
                    when=time.time()+int(retry) if retry.isdigit() else parsedate_to_datetime(retry).timestamp()
                except (ValueError,TypeError,OverflowError):
                    when=time.time()+60
                state["retry_at"]=max(time.time()+1.2,when)
            if isinstance(exc,requests.RequestException) and site in rules or str(exc).startswith("HTTP 5"):
                state["failures"]=prev.get("failures",0)+1
                state["retry_at"]=time.time()+2**min(10,state["failures"])
                blocked.add(site)
            if site not in rules or str(exc).startswith("rate limit") or str(exc) in {"HTTP 401", "HTTP 403"}:
                blocked.add(site)
        if prev and prev.get("checksum")!=state.get("checksum"):
            state["history"]=[*prev.get("history",[]),{k:v for k,v in prev.items() if k!="history"}]
        elif prev.get("history"):
            state["history"]=prev["history"]
        log[url]=state
        save(dest,log)
        for item in group:
            print(item["id"],state["status"],state.get("reason",""),
                  state.get("locators",{}).get(item["locator"],""),flush=True)
    return log


def quarantine(path: Path) -> list[dict]:
    """Import local submissions as pending only. Never follow submitted links."""
    if path.stat().st_size>MAX_BYTES:
        raise ValueError("size")
    if path.suffix==".csv":
        with path.open(encoding="utf-8-sig") as f:
            rows=list(csv.DictReader(f))
    elif path.suffix in {".xml",".rss",".atom"}:
        raw=path.read_bytes()
        if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper() or b"\0" in raw:
            raise ValueError("entities")
        tree=ET.fromstring(raw)
        rows=[]
        for node in tree.findall(".//{*}item")+tree.findall(".//{*}entry"):
            link=node.find("{*}link")
            if link is not None:
                rows.append({"url":link.get("href") or link.text,"title":node.findtext("{*}title")})
    elif path.suffix==".json":
        rows=json.loads(path.read_text("utf8"))
        if isinstance(rows,dict):
            rows=rows["items"]
    elif path.suffix==".pdf":
        # Only inspect the specified page of an explicitly licensed local copy.
        meta=json.loads(path.with_suffix(".rights.json").read_text("utf8"))
        if meta.get("allow_read") is not True or not meta.get("license") or not meta.get("locator"):
            raise ValueError("PDF rights")
        page=str(int(meta["page"]))
        if int(page)<1:
            raise ValueError("page")
        result=subprocess.run(["pdftotext","-f",page,"-l",page,"-enc","UTF-8",str(path.resolve()),"-"],
                              check=True,timeout=8,capture_output=True)
        rows=[{**meta,"locator_found":meta["locator"] in result.stdout.decode("utf8")}]
    elif path.suffix==".jsonl":
        rows=[json.loads(line) for line in path.read_text("utf8").splitlines()]
    else:
        raise ValueError("format")
    if not isinstance(rows,list) or len(rows)>2000:
        raise ValueError("row count")
    output=[]
    for r in rows:
        if not isinstance(r,dict) or not isinstance(r.get("url"),str):
            raise ValueError("metadata")
        if urlsplit(r["url"]).scheme!="https":
            raise ValueError("HTTPS required")
        if r.get("timestamp") and not re.fullmatch(r"\d+:[0-5]\d:[0-5]\d",r["timestamp"]):
            raise ValueError("timestamp")
        if any(item["url"]==r["url"] and item.get("locator")==r.get("locator") or
               r.get("note") and SequenceMatcher(None,item.get("note","")[:500],r["note"][:500]).ratio()>.94 for item in output):
            continue
        output.append({**r,"status":"pending","index":False})
    return output
