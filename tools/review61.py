"""Read-only review material and a local ballot. Never send requests from this page."""
from __future__ import annotations

from base64 import b64encode
from collections import Counter
from contextlib import closing
from datetime import date
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import sqlite3
from typing import Literal

from .batch57 import ALIAS,HEX
from .editor60 import measure,lines
from .prepare40 import Strict,PRIVATE,canonical
from .store59 import (check_ready,connect,current,data,digest,ingest,logical,publish,safe,stream)
from .warehouse59 import examples,ROOT
from pydantic import Field


class Ballot(Strict):
    version: Literal["6.1"]
    item: str=Field(pattern=ALIAS)
    digest: str=Field(pattern=HEX)
    role: Literal["teacher","owner"]
    reviewer: str=Field(pattern=ALIAS)
    verdict: Literal["accept","revise","unsure","reject","revoke"]
    reason: str=Field(min_length=8,max_length=300)
    day: date
    serious: bool


def validate(db: sqlite3.Connection,raw: dict) -> Ballot:
    record=Ballot.model_validate_json(data(raw))
    if (record.day>date.today() or canonical(record.reviewer) in {"codex","unknown","system","ai","assistant"}
            or PRIVATE.search(record.reason+" "+record.reviewer)
            or record.serious and record.verdict=="accept"):
        raise ValueError("invalid ballot")
    row=db.execute("""SELECT body FROM active JOIN history USING(kind,id,revision)
                      WHERE kind='candidates' AND id=?""",(record.item,)).fetchone()
    if not row:
        raise ValueError("unknown item")
    item=json.loads(row[0])
    if item.get("digest")!=record.digest or canonical(item["candidate"]["author"])==canonical(record.reviewer):
        raise ValueError("self approval or changed item")
    return record


def import_ballots(db: sqlite3.Connection,source: Path,target: Path) -> dict:
    def converted():
        for raw in stream(source):
            item=validate(db,raw)
            yield dict(id=digest(raw),payload=raw,previous=None)
    publish(target,"decisions",converted(),source="pc-review")
    return ingest(db,target)


PAGE="""<!doctype html><html lang="vi"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-SCRIPT_HASH'; style-src 'unsafe-inline'; media-src data:">
<title>Thẩm định bản thảo · DAW Learning</title>
<style>
body{font:17px/1.6 system-ui;color:#dae7f5;background:#101724;max-width:1050px;margin:2rem auto;padding:1rem}
h1,h2{line-height:1.25;color:#a5e1f4}label,button{display:inline-block;margin:.4rem}
select,input,textarea,button{font:inherit;color:inherit;background:#1e2d42;border:1px solid #677f9e;border-radius:8px;padding:.5em}
article{scroll-margin-top:13rem;padding:1rem 2rem;margin:1em 0;border:1px solid #435877;border-radius:12px;overflow-wrap:anywhere}
details{padding:1em;background:#182638}small{color:#c5daef}textarea{width:95%}
button{cursor:pointer}summary{cursor:pointer}nav{background:#101724;padding:.25em;border-block:1px solid #435877}
:focus-visible{outline:3px solid #a3f7ed}select{max-width:16em}
</style>
<h1>Thẩm định bản thảo</h1>
<p>Chỉ dùng mã ẩn danh. Kiểm từng nguồn và tệp. Mỗi quyết định chỉ có hiệu lực cho một phiên bản. Xuất phiếu trước khi đóng trang. Không có phê duyệt mặc định.</p>
<label>Mã người duyệt <input id="reviewer" maxlength="40"></label>
<label>Vai trò <select id="role"><option value="">Chọn vai trò</option><option value="teacher">Chuyên môn</option><option value="owner">Quyền sử dụng</option></select></label>
<nav id="filters"><button id="save">Xuất phiếu đã điền</button> <output id="total"></output><div id="selects"></div></nav>
"""
SCRIPT="""
const el=id=>document.getElementById(id);
const cards=Array.from(document.querySelectorAll("article"));
const fields={task:"Nhiệm vụ",genre:"Thể loại",source:"Nguồn",language:"Ngôn ngữ",risk:"Rủi ro"};
const filters=[];
function apply(){
 let count=0;
 for(const c of cards){
  c.hidden=filters.some(([key,s])=>s.value && c.dataset[key]!==s.value);
  if(!c.hidden)count++;
 }
 el("total").textContent=count+" mục";
}
for(const [key,title] of Object.entries(fields)){
 const label=document.createElement("label");
 const s=document.createElement("select");
 label.textContent=title+" ";
 s.add(new Option("Tất cả",""));
 for(const v of [...new Set(cards.map(c=>c.dataset[key]))].sort())s.add(new Option(v,v));
 s.onchange=apply;
 label.append(s);el("selects").append(label);filters.push([key,s]);
}
apply();
document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>{if(e.target!==a)a.pause()}),true);
el("save").onclick=()=>{
 const reviewer=el("reviewer").value.trim(),role=el("role").value;
 if(!/^[a-zA-Z0-9_-]{2,40}$/.test(reviewer)||!role)return alert("Cần mã người duyệt và vai trò.");
 const rows=[];
 for(const c of cards){
  const verdict=c.querySelector("select").value,reason=c.querySelector("textarea").value.trim(),serious=c.querySelector("input").checked;
  if(!verdict&&!reason&&!serious)continue;
  if(!verdict||reason.length<8||(serious&&verdict==="accept"))return alert("Kiểm tra phiếu "+c.dataset.item);
  const date=new Date();date.setMinutes(date.getMinutes()-date.getTimezoneOffset());
  rows.push(JSON.stringify({version:"6.1",item:c.dataset.item,digest:c.dataset.digest,reviewer,role,verdict,reason,serious,day:date.toISOString().slice(0,10)}));
 }
 if(!rows.length)return alert("Chưa có phiếu.");
 const a=document.createElement("a");
 a.href=URL.createObjectURL(new Blob([rows.join("\\n")+"\\n"],{type:"application/x-ndjson"}));
 a.download="ballots.jsonl";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
"""


def page(db: sqlite3.Connection,out: Path) -> int:
    keys=list(lines("reviews"))
    fingerprint=logical(db)
    count=0
    with out.open("x",encoding="utf8",newline="\n") as f:
        f.write(PAGE.replace("SCRIPT_HASH",b64encode(sha256(SCRIPT.encode()).digest()).decode()))
        for r in examples(db):
            uid=r["lesson"]
            attrs=dict(item=uid,digest=r["candidate_digest"],source=r["provenance"],genre=r["genre"],
                       language="vi" if any(ord(c)>126 for c in r["request"]) else "Chưa xác nhận",
                       risk="Đo đạc" if r["readings"] else "Ý định" if r["task"]=="intent" else "Diễn giải",task=r["task"])
            f.write("<article "+" ".join(f'data-{k}="{escape(v)}"' for k,v in attrs.items())+">")
            f.write("<small>"+escape(uid+" · "+r["genre"]+" · "+r["task"]+" · "+r["provenance"])+"</small>")
            f.write("<h2>"+escape(r["request"])+"</h2><p>"+escape(r["goal"])+"</p>")
            for turn in r["prior"]:
                f.write("<p>"+escape(turn["question"]+" — "+turn["response"])+"</p>")
            if r.get("before"):
                f.write("<p>"+escape(json.dumps(r["before"],ensure_ascii=False))+"</p>")
            for m in r["readings"]:
                f.write("<p>"+escape(" · ".join(str(m[k]) for k in ("method","window","criterion","value","unit")))+"</p>")
            if re.fullmatch(r"local-60-review-\d\d",uid):
                row=keys[int(uid[-2:])-1]
                if kb_digest(row)==r["source_revision"]:
                    _,_,_,raw=measure(row[1])
                    if raw.startswith(b"RIFF"):
                        f.write('<audio controls preload="metadata" src="data:audio/wav;base64,'+b64encode(raw).decode()+'"></audio>')
            f.write("<details><summary>Xem đáp án, giới hạn và phiên bản</summary>")
            for field in ("proposed_answer","limit","recheck","origin","source_revision","candidate_digest"):
                if field in {"limit","recheck"} and r[field] in r["proposed_answer"]:
                    continue
                label={"limit":"Giới hạn","recheck":"Nghe lại","origin":"Nguồn gốc","source_revision":"Mã nguồn","candidate_digest":"Mã bản thảo","proposed_answer":"Gợi ý"}[field]
                f.write("<p><small>"+label+"</small><br>"+escape(r[field])+"</p>")
            f.write("""</details><label>Quyết định <select><option value="">Chưa duyệt</option><option value="accept">Chấp nhận</option><option value="revise">Cần sửa</option><option value="unsure">Chưa rõ</option><option value="reject">Từ chối</option></select></label>
<label><input type="checkbox"> Lỗi nghiêm trọng</label>
<label>Lý do <textarea maxlength="300" rows="2"></textarea></label></article>""")
            count+=1
        f.write("<script>"+SCRIPT+"</script></html>")
    if logical(db)!=fingerprint:
        raise ValueError("changed while rendering")
    return count


def kb_digest(row: list[str]) -> str:
    from coach.knowledge import digest
    return digest(row)
