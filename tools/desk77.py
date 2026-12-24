"""Local editorial triage, isolated from train/dev/test. Never issues a ballot."""
from collections import Counter
from contextlib import closing
from html import escape
from pathlib import Path
import json
import os
import sqlite3
from .policy69 import status,QUOTA
from .warehouse59 import ROOT,examples
from .review61 import page
from .store59 import logical,data,safe
from .calibration69 import write

TASKS={"intent":20,"teaching":60,"review":20}


def issues(r:dict)->list[str]:
    missing=[]
    if r.get("genre")=="Chưa chỉ định":
        missing.append("Kiểm tra thể loại nếu có căn cứ")
    if r["task"]=="teaching" and not r.get("references"):
        missing.append("Đối chiếu nguồn hoặc xác nhận ví dụ nguyên tác")
    if r["task"]=="intent":
        if not r.get("before"):
            missing.append("Thiếu trạng thái đầu")
        missing.append("Đối chiếu lệnh cấm và trạng thái sau")
    if r["task"]=="review":
        if not r.get("readings"):
            missing.append("Thiếu phép đo")
        missing.append("Lặp phép đo, kiểm đơn vị và hướng A/B")
    for k in ("recheck","limit","proposed_answer"):
        if not r.get(k):
            missing.append("Thiếu "+k)
    return missing


def triage(report:dict,rows:list[dict])->dict:
    if report["states"].get("pending",0)!=len(rows) or len({r["lesson"] for r in rows})!=len(rows):
        raise ValueError("row drift")
    flags=Counter(flag for r in rows for flag in issues(r))
    if sum(report["states"].values())!=report["physical"]["candidates"]:
        raise ValueError("state drift")
    first={k:max(0,n-max(0,QUOTA_TASK[k]-report["deficit"][k]["train"])) for k,n in TASKS.items()}
    report.update(initial_deficit=first,triage=flags,task_and_genre={k:Counter(
        r["genre"] for r in rows if r["task"]==k) for k in TASKS},
        debt={str(n):max(0,n-report["splits"]["train"]) for n in (100,500,2000,10000,25000,50000)},
        unique_training_units=report["tokenized"] if report["checks"]["export"] else 0,
        unverified_topics=len(rows)-report["verified"],topics=QUOTA["topics"],
        reason="Human review and rights are independent gates. Pending is not train.")
    return report


QUOTA_TASK={"intent":10000,"teaching":30000,"review":10000}


def desk(report:dict,rows:list[dict])->str:
    html="""<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><title>Kiểm kê bài học</title>
<style>body{font:16px/1.55 system-ui;background:#101929;color:#deebff;margin:3rem auto;max-width:1100px}
h1,h2,a{color:#9adced}td,th{padding:9px;border-bottom:1px solid #334259;text-align:left}
table{width:100%;border-collapse:collapse}input,select{padding:10px;margin:10px;border-radius:7px}
thead{position:sticky;top:0;background:#20304a}code{font-size:14px;color:#c7b8fa}</style>
<h1>Kiểm kê bài học · PC</h1><a href="review.html">Mở phiếu duyệt từng bản</a>
<p>Đọc đầu vào, tự làm và ghi nhận định trước khi mở đáp án. Bảng này chỉ gợi ý việc cần kiểm.</p>"""
    html+="<p>"+escape(" · ".join(f"{k} {v}" for k,v in {**report["states"],**report["splits"]}.items()))+"</p>"
    html+="<p>Thiếu xác nhận · "+escape(str(dict(report["issues"])))+"</p>"
    html+="<details><summary>17 chủ đề · chỉ tiêu và số còn thiếu</summary><table>"
    for k,n in report["topics"].items():
        html+=f"<tr><td>{escape(k)}</td><td>{n}</td><td>{report['topic_deficit'][k]}</td></tr>"
    html+="</table></details><label>Nhóm <select id='task'><option value=''>Tất cả</option>"
    html+="".join(f"<option>{k}</option>" for k in TASKS)
    html+="""</select></label><label>Lọc theo mã, thể loại hoặc việc cần kiểm <input id="filter"></label>
<output></output><table id='drafts'><thead><tr><th>Phiếu · phiên bản</th><th>Nhóm</th><th>Thể loại</th><th>Kiểm tra thêm</th></tr></thead><tbody>"""
    for r in rows:
        fields=[r["lesson"]+" · "+r["candidate_digest"][:10],r["task"],r["genre"]," · ".join(issues(r))]
        html+="<tr>"+"".join("<td>"+escape(s)+"</td>" for s in fields)+"</tr>"
    return html+"""</tbody></table><script>
const task=document.querySelector('#task'),search=document.querySelector('#filter');
function refresh(){
 let count=0;
 for(const r of document.querySelectorAll('#drafts tbody tr')){
  r.hidden=(task.value!==''&&task.value!==r.cells[1].textContent)||!r.textContent.toLowerCase().includes(search.value.toLowerCase());
  if(!r.hidden)count++;
 }
 document.querySelector('output').textContent=count+' phiếu';
}
task.onchange=refresh;search.oninput=refresh;refresh()
</script></html>"""


def build(out:Path)->dict:
    report=status()
    with closing(sqlite3.connect(safe(ROOT/"editorial.sqlite3").as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        rows=list(examples(db))
        if logical(db)!=report["logical"] or page(db,out/"review.html")!=len(rows):
            raise ValueError("changed generation")
        report=triage(report,rows)
        (out/"desk.html").write_text(desk(report,rows),encoding="utf8")
        (out/"data.json").write_bytes(data(report))
        write(out)
    return report


if __name__=="__main__":
    r=build(Path(os.environ["DAW_RUN"]))
    print(r["states"],r["initial_deficit"],r["triage"])
