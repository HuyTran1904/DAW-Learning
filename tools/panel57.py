"""Local, version-bound independent review of open lessons. No grant or grade is created."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import date
from html import escape
from io import StringIO
import json
import os
from pathlib import Path
import re

from api.coaching import Question,coach
from api.labs37 import workshops
from coach import knowledge as kb
from coach.lab_audio import example
from coach.practice_score import wav_pair
from hashlib import sha256
from .retrieval57 import panel

COLUMNS=["key","digest","group","reviewer","date","source","correct","repeatable",
         "understandable","serious_error","outcome","note"]


def issue(folder: Path,manifest: list[dict]) -> None:
    with (folder/"review.csv").open("x",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(manifest)


def validate(rows: list[dict],manifest: list[dict]) -> dict:
    expected={r["key"]:r for r in manifest}
    if (len(expected)!=len(manifest) or len(rows)!=len(expected)
            or {r.get("key") for r in rows}!=set(expected)):
        raise ValueError("missing, extra or duplicate entry")
    total=Counter()
    submitted=Counter()
    flags=0
    for r in rows:
        if (set(r)!=set(COLUMNS) or any(v is None for v in r.values())
                or any(r[k]!=v for k,v in expected[r["key"]].items())):
            raise ValueError("changed lesson or form")
        total[r["group"]]+=1
        if not any(r[k].strip() for k in COLUMNS[3:]):
            continue
        if (not re.fullmatch(r"[A-Za-z0-9_-]{2,40}",r["reviewer"])
                or r["reviewer"].lower() in {"codex","ai","assistant","system","unknown"}
                or not r["note"].strip() or len(r["note"])>300
                or r["outcome"] not in {"pass","revise","unsure"}
                or date.fromisoformat(r["date"])>date.today()
                or any(r[k] not in {"yes","no","unsure"} for k in COLUMNS[5:10])):
            raise ValueError("incomplete ballot")
        if r["outcome"]=="pass" and (r["serious_error"]!="no" or any(r[k]!="yes" for k in COLUMNS[5:9])):
            raise ValueError("contradictory ballot")
        flags+=int(r["serious_error"]=="yes")
        submitted[r["group"]]+=1
    return dict(status="REVIEW_REQUIRED" if submitted else "NOT_RUN",total=dict(total),
                submitted={k:submitted[k] for k in total},serious_flags=flags,training_permission=False)


def count(folder: Path,manifest: list[dict]) -> dict:
    sheet=folder/"review.csv"
    if sheet.is_symlink() or sheet.stat().st_size>256*1024:
        raise ValueError("invalid form")
    with sheet.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=COLUMNS:
            raise ValueError("unexpected columns")
        return validate(list(reader),manifest)


def material() -> list[tuple[dict,list[str]]]:
    generation=kb.active()
    results=[]
    def card(key: str,group: str,fields: list[str],signature: object) -> None:
        digest=kb.digest([generation,fields,signature])
        results.append((dict(key=key,group=group,digest=digest),fields))
    for item in workshops(kb.DEFAULT):
        self_guided=item.pair=="self"
        hashes=[]
        if not self_guided:
            scores=[example(item.pair,v) for v in (False,True)]
            hashes=[sha256(blob).hexdigest() for blob in
                    (*wav_pair(*scores),*[s.midi() for s in scores])]
        instructions=("Thử trong FL Studio trên bản sao, giữ hai lần xuất riêng và cùng mốc."
                      if self_guided else "Mở bài trong Học tập, thử nghe giấu đáp án trước khi xem nhãn và đối chiếu MIDI.")
        card(item.id,"workshop",[item.title,item.style,item.goal,instructions,item.action,item.listen,item.check,
                               item.exception,item.reference,item.section,item.url],[item.model_dump(),hashes])
    for i,row in enumerate(panel(),1):
        answer=coach(Question(question=row["question"],daw="FL Studio",local=False,rerank=False))
        sources=[f"{s.author} · {s.title} · {s.section} · {s.url}" for s in answer.sources]
        # Do not prime the reader with expected labels, rankings or model identity.
        card(f"Q{i:02}","fl",[row["question"],answer.summary,answer.explanation,answer.next_action,
             answer.practice,answer.verify,*answer.limitations,*sources],
             [s.id for s in answer.sources])
    if len(results)!=59 or kb.active()!=generation:
        raise ValueError("changed index, withdrawn lesson or incomplete review")
    return results


def booklet(entries: list[tuple[dict,list[str]]]) -> str:
    f=StringIO()
    f.write("""<!doctype html><html lang="vi"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Thẩm định bài học · PC</title><style>body{background:#101926;color:#edf4fa;font:17px/1.65 system-ui;
max-width:900px;margin:2em auto}section{padding:1em;border-top:1px solid #536e89;overflow-wrap:anywhere}
h2{color:#97dafa}small{color:#bdc7d9}</style><h1>Thẩm định bài học trên máy</h1>
<p>Dùng phiếu review.csv riêng. Kiểm nguồn và thao tác, ghi một nhận xét cụ thể cho mỗi quyết định.
Chỉ dùng mã ẩn danh. Không ghi tên thật, đường dẫn hoặc nội dung bài cá nhân.</p>""")
    for record,fields in entries:
        f.write("<section><small>"+escape(record["key"])+"</small><h2>"+escape(fields[0])+"</h2>")
        f.write("".join("<p>"+escape(s)+"</p>" for s in fields[1:] if s)+"</section>")
    f.write("</html>")
    return f.getvalue()


def check_booklet(folder: Path,entries: list[tuple[dict,list[str]]]) -> None:
    page=folder/"lessons.html"
    if (page.is_symlink() or page.stat().st_size>2*1024*1024
            or page.read_text("utf8")!=booklet(entries)):
        raise ValueError("changed lesson or form")


def main() -> None:
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",type=Path)
    args=cli.parse_args()
    root=Path(".local-grading/road40/5.7").resolve()
    folder=(args.check or Path(os.environ["DAW_RUN"])).resolve()
    if folder.parent!=root or not folder.is_dir():
        raise ValueError("use road40 with isolated 5.7 directory")
    entries=material()
    manifest=[r for r,_ in entries]
    if not args.check:
        issue(folder,manifest)
        with (folder/"lessons.html").open("x",encoding="utf8") as f:
            f.write(booklet(entries))
    check_booklet(folder,entries)
    print(json.dumps(count(folder,manifest)))


if __name__=="__main__":
    main()
