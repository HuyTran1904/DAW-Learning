"""Read public manual locators. Store only status, hashes and existing catalog metadata."""
from __future__ import annotations

from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
import unicodedata
from urllib.parse import urlsplit,urldefrag,urljoin
from urllib.robotparser import RobotFileParser

import requests
from coach import knowledge as kb

HOSTS=frozenset("""www.image-line.com musictheory.pugetsound.edu learningmusic.ableton.com
splice.com www.fabfilter.com manual.audacityteam.org www.ableton.com openmusictheory.github.io
developer.mozilla.org www.soundonsound.com izotope.com docs.scipy.org librosa.org www.shure.com
numpy.org newt.phys.unsw.edu.au doc.sccode.org www.allaboutjazz.com roam.macewan.ca
blog.soundtrap.com www.itu.int csound.com www.animations.physics.unsw.edu.au""".split())
AGENT="DAWLearningReferenceCheck"
ROOT=Path(".local-grading/road40/5.7/source-audit").resolve()


def words(text: str) -> str:
    return " ".join(re.findall(r"[^\W_]+",unicodedata.normalize("NFKC",text).casefold()))


class Visible(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts:list[str]=[]
        self.hidden=0

    def handle_starttag(self,tag: str,attrs: list) -> None:
        if tag in {"script","style","noscript","template","nav","footer","head"}:
            self.hidden+=1

    def handle_endtag(self,tag: str) -> None:
        if tag in {"script","style","noscript","template","nav","footer","head"}:
            self.hidden=max(0,self.hidden-1)

    def handle_data(self,text: str) -> None:
        if not self.hidden:
            self.parts.append(text)


def extract(raw: bytes) -> str:
    parser=Visible()
    parser.feed(raw.decode("utf8",errors="replace"))
    parser.close()
    return " "+words(" ".join(parser.parts))+" "


def locate(visible: str,locator: str) -> str:
    needle=words(locator)
    return "MATCH" if needle and " "+needle+" " in visible else "MISSING"


def allowed(url: str,host: str) -> bool:
    parsed=urlsplit(url)
    return (host in HOSTS and parsed.scheme=="https" and parsed.netloc==host and
            not parsed.query and not parsed.fragment)


def summarize(records: list[dict]) -> dict:
    counts=Counter(r["status"] for r in records)
    return dict(rows=len(records),readable=counts["MATCH"]+counts["MISSING"],
                matched=counts["MATCH"],statuses=dict(counts),entailment="NOT_RUN",training_grants=0)


def fetch_host(host: str,group: dict[str,list[dict]]) -> list[dict]:
    output=[]
    last=0.
    delay=2.
    robots=RobotFileParser()
    stop=False
    def fetch(url: str,policy: bool=False) -> tuple[str,bytes,str]:
        nonlocal last,stop
        for _ in range(4):
            if stop or not allowed(url,host) or not policy and not robots.can_fetch(AGENT,url):
                return "BLOCKED",b"",url
            time.sleep(max(0,last+delay-time.monotonic()))
            last=time.monotonic()
            try:
                with session.get(url,allow_redirects=False,timeout=(5,12),stream=True) as r:
                    if r.is_redirect:
                        url=urljoin(url,r.headers["Location"])
                        continue
                    if r.status_code==404 and policy:
                        return "OK",b"User-agent: *\nAllow: /",url
                    if r.status_code in {401,403,429,503}:
                        stop=True
                        return "BLOCKED",b"",url
                    if r.status_code!=200:
                        return "HTTP_"+str(r.status_code),b"",url
                    if not policy and "html" not in r.headers.get("Content-Type","").lower():
                        return "UNSUPPORTED",b"",url
                    body=bytearray()
                    for part in r.iter_content(32768):
                        body.extend(part)
                        if len(body)>3_000_000 or time.monotonic()-last>20:
                            return "LIMIT",b"",url
                    return "OK",bytes(body),url
            except requests.RequestException as exc:
                return type(exc).__name__,b"",url
        return "REDIRECT",b"",url

    with requests.Session() as session:
        session.headers["User-Agent"]=AGENT+"/1.0 (public documentation locator check)"
        ready=False
        for url,rows in group.items():
            key=kb.digest([url,rows])
            cache=ROOT/(key+".json")
            if cache.exists():
                cached=json.loads(cache.read_bytes())
                if [r["key"] for r in cached]!=[x["key"] for x in rows]:
                    raise ValueError("mismatched cache")
                output.extend(cached)
                continue
            if not ready:
                status,body,_=fetch("https://"+host+"/robots.txt",True)
                if status!="OK":
                    stop=True
                else:
                    robots.parse(body.decode("utf8",errors="replace").splitlines())
                    delay=max(delay,robots.crawl_delay(AGENT) or 0)
                    rate=robots.request_rate(AGENT)
                    if rate:
                        delay=max(delay,rate.seconds/max(1,rate.requests))
                    if delay>30:
                        stop=True
                ready=True
            status,raw,final=fetch(url)
            text=extract(raw) if status=="OK" else ""
            if status=="OK" and len(text.strip())<100:
                status="EMPTY"
            result=[dict(**r,status=locate(text,r["locator"]) if status=="OK" else status,
                         url=url,final=final if allowed(final,host) else None,
                         seen=datetime.now(timezone.utc).isoformat(),sha256=sha256(raw).hexdigest() if raw else None)
                    for r in rows]
            if status=="OK":
                tmp=cache.with_suffix(".part")
                tmp.write_text(json.dumps(result,ensure_ascii=False),encoding="utf8")
                tmp.replace(cache)
            output.extend(result)
        print(host,summarize(output),flush=True)
    return output


def main() -> None:
    import os
    out=Path(os.environ["DAW_RUN"]).resolve()
    if out.parent!=ROOT.parent:
        raise ValueError("isolated 5.7 run required")
    ROOT.mkdir(exist_ok=True)
    rows=kb.catalog()
    if len(rows)>510:
        raise ValueError("recheck catalog budget")
    ids=Counter(r["id"] for r in rows)
    denied=set(kb.revoked(kb.DEFAULT))
    groups=defaultdict(lambda:defaultdict(list))
    output=[]
    for row in rows:
        url=urldefrag(row["url"]).url
        host=urlsplit(url).netloc
        item=dict(key=kb.chapter_key(row["id"],row["section"],unique=ids[row["id"]]==1),
                  locator=row.get("locator") or row["section"],revision=row.get("checksum") or kb.digest(row))
        if not allowed(url,host) or not kb.permitted(row) or row["id"] in denied:
            output.append(dict(**item,status="BLOCKED"))
            continue
        groups[host][url].append(item)
    if sum(map(len,groups.values()))>398:
        raise ValueError("URL budget")
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(fetch_host,h,groups[h]) for h in sorted(groups,key=lambda h:-len(groups[h]))]
        for f in futures:
            output.extend(f.result())
    if len(output)!=len(rows) or len({r["key"] for r in output})!=len(rows):
        raise ValueError("incomplete check")
    with (out/"sources.json").open("x",encoding="utf8") as f:
        json.dump(sorted(output,key=lambda r:r["key"]),f,ensure_ascii=False,indent=2)
    print(summarize(output))


if __name__=="__main__":
    main()
