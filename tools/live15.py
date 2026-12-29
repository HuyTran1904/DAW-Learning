"""Run the installed UI against the regular API. Default and report never generate."""
from __future__ import annotations

import argparse
import asyncio
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import socket
import sqlite3
import subprocess
from threading import Thread
import time

import httpx
import uvicorn

from coach import quota15 as quota, teacher15
from coach.budget11 import Budget
from coach.trials12 import LIBRARY, ROOT

QUESTIONS={
    "G1":"Lỡ Ctrl+A chọn sạch nốt trong Piano roll, bỏ chọn để chỉ sửa đuôi một nốt ra sao?",
    "G2":"Tăng velocity kick và giảm velocity hi-hat, giữ tempo.",
    "G3":"Muốn bass nhường kick mà máy không có Fruity Limiter, nén thế nào?",
}


def rehearsal(req:httpx.Request) -> httpx.Response:
    p=json.loads(json.loads(req.content)["contents"][0]["parts"][0]["text"])
    example=dict(interpreted_intent=p["intent"],evidence_ids=p["ids"],claims=p["facts"],action_ids=p["actions"],
        revision=p["revision"],hypothesis="Có thể bạn đang chú ý cả câu thay vì từng nhịp.",
        explanation="Hãy hình dung tiếng bước chân đều khi đếm thầm." if p["follow"] else "So từng chỗ giúp tai nhận ra sự khác biệt.",
        exercise="Thử ngân theo một đoạn ngắn.",self_check="Đảo thứ tự nghe rồi kiểm lại.",
        follow_up="Bạn nhận ra điểm khác ở đâu?",uncertainty="Cảm giác còn tùy đoạn nhạc.")
    if p.get("goal")=="selection":
        example.update(explanation="Vùng sáng chỉ cho biết những nốt đang được chọn.",
                       hypothesis="Có thể màu nốt làm bạn tưởng các nốt đã mất.",
                       exercise="Thử so màu và vị trí các nốt trên bản sao.",
                       self_check="Hãy đếm lại để chắc rằng số nốt vẫn giữ nguyên.",
                       follow_up="Bạn còn thấy vùng sáng nào quanh các nốt không?",
                       uncertainty="Màu hiển thị còn tùy cách bạn đặt giao diện.")
    elif p["intent"]=="sidechain":
        example.update(explanation="Mức đều cả đoạn khác với mức thay đổi theo nhịp trống.",
                       hypothesis="Có thể hai tiếng che nhau khi vang cùng lúc.",
                       exercise="Thử nghe riêng tiếng trầm rồi nghe cùng tiếng trống.",
                       self_check="Hãy so lúc trống vào với khoảng giữa hai nhịp.",
                       follow_up="Bạn có bộ nén nào nhận tín hiệu ngoài không?",
                       uncertainty="Chưa có bản thu để kết luận về đoạn này.")
    elif p.get("basis")=="midi":
        example.update(explanation="Mỗi ô cần được so với cùng một tiếng đếm.",
                       hypothesis="Có thể vị trí lệch nhịp là điểm nhấn có chủ ý.",
                       exercise="Thử gõ theo phách ở từng ô rồi nghe cả câu.",
                       self_check="Hãy đối chiếu ô đầu với ô sau trên lưới.",
                       follow_up="Bạn muốn bám lưới hay muốn giữ độ nhún?",
                       uncertainty="Vị trí nốt chưa cho biết bạn nghe được gì.")
        if directions:=teacher15.bar_contrast(tuple(p["facts"])):
            example.update(explanation=dict(reference="So với A",subject="đầu nốt",version="ở bản B",
                early=directions[0],anchor="lưới hơn",first="ở ô trước",link="nhưng",
                late=directions[1],second_anchor="lưới hơn",second="ở ô sau"))
    if p.get("basis") in ("gain","uncertain"):
        example.update(hypothesis="Có thể mức phát làm lệch lựa chọn.",
                       explanation="Cân mức giúp bạn so hai bản ở cùng một mốc.",
                       exercise="Thử nghe cùng mốc sau khi cân mức.",
                       self_check="Hãy đảo thứ tự nghe rồi so lại cùng đoạn.",
                       follow_up="Bạn có nghe giống nhau khi đảo thứ tự không?",
                       uncertainty="Hai bản có thể nghe giống nhau sau khi cân mức.")
    if p.get("basis")=="uncertain":
        example.update(follow_up="Bạn so hai bản ở cùng mốc nào?",
                       uncertainty="Mức phát quá thấp nên chưa thể kết luận.")
    if p["follow"]=="second":
        example.update(explanation="Gõ tay theo tiếng riêng giúp nhớ lúc tiếng đó xuất hiện.",
                       exercise="Thử gõ theo từng tiếng rồi nghe lại cả nhịp.")
    if p["follow"]=="masked":
        example.update(explanation="Giữ nguyên nền giúp bạn so điểm nhấn trong cả câu.",
                       exercise="Thử gõ theo lúc tiếng trống xuất hiện trên nền nhịp.")
    if p["follow"]=="reversed":
        example.update(explanation="Che tên bản nghe giúp bạn tập trung vào cùng một chỗ.",
                       exercise="Thử nghe một đoạn ngắn khi chưa nhìn tên bản.")
        if p.get("basis") in ("gain","uncertain"):
            example.update(self_check="Hãy so từng bản ở cùng mốc khi che nhãn.",
                           follow_up="Bạn muốn lặp lại đoạn nào ở cùng mức?")
    if p["follow"]=="easier":
        example.update(exercise="Thử đếm thầm khi nghe cùng một đoạn ngắn.")
        if p.get("goal")=="selection":
            example.update(explanation="Vùng sáng cho biết nốt nào đang được chọn.",
                           exercise="Thử đếm số nốt trước và sau trên bản sao.")
        if p.get("basis") in ("gain","uncertain"):
            example.update(explanation="Nghe cùng chỗ để so hai bản đã cân mức.",
                           hypothesis="Có thể thứ tự nghe ảnh hưởng đến lựa chọn.",
                           exercise="Thử lặp một đoạn ngắn ở cùng mốc.",
                           self_check="Hãy nghe lại đoạn đó với thứ tự khác.",
                           follow_up="Bạn nghe bản nào trước khi so lại?",
                           uncertainty="Nghe giống nhau cũng là một kết quả hợp lệ.")
            if p.get("basis")=="uncertain":
                example.update(uncertainty="Mức quá thấp nên chưa đủ dữ liệu để so.")
    if p.get("basis") in ("gain","uncertain"):
        for field in teacher15.FIELDS:
            example[field]=example[field].lower().rstrip(".?").split()
    return httpx.Response(200,json=dict(modelVersion=quota.MODEL,
        candidates=[dict(finishReason="STOP",content=dict(parts=[dict(text=json.dumps(example))]))],
        usageMetadata=dict(promptTokenCount=140,candidatesTokenCount=110,thoughtsTokenCount=10,totalTokenCount=260)))


def samples(work:Path) -> None:
    import numpy as np
    import soundfile as sf
    import mido
    t=np.arange(96000)/48000
    for name,gain,deltas in (("A",.24,(24,6)),("B",.12,(8,18))):
        sf.write(work/(name+".wav"),gain*np.sin(2*np.pi*410*t),48000,subtype="PCM_16")
        f=mido.MidiFile(type=0,ticks_per_beat=480)
        tr=f.add_track()
        last=0
        for i,delta in enumerate(deltas):
            start=1920*i+delta
            tr.append(mido.Message("note_on",note=42,velocity=86,channel=9,time=start-last))
            tr.append(mido.Message("note_off",note=42,channel=9,time=60))
            last=start+60
        f.save(work/(name+".mid"))


def receipt(b:Budget,case:str,dom:dict,live:bool) -> dict:
    item=teacher15.matrix_entry(b,case)
    if not item or item.row["id"]!=dom.get("id"):
        return dict(case=case,status="FAIL",reason="unverified")
    a=item.audit
    # Recheck the display at the time of the request even after other cases
    # consumed their slots or the operator closed the grant.
    with closing(sqlite3.connect(b.file.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        count=db.execute("""SELECT COUNT(*) FROM requests15 WHERE scope='matrix'
            AND substr(slot,1,?)=? AND rowid <= (SELECT rowid FROM requests15 WHERE id=?)""",
            (len(quota.VERSION)+1,quota.VERSION+":",dom.get("id"))).fetchone()[0]
    valid=(item.verified(mock=not live)
        and dom.get("remaining")==len(quota.CASES)-count
        and a["digest"]==dom.get("digest") and dom.get("displayed") is True)
    return dict(case=case,status="PASS" if valid else "FAIL",audit=a,dom=dom,
                created=item.row["created"],nano_usd=item.row["cost"])


def run(work:Path,b:Budget,live:bool,cases:list[str],question:str="") -> int:
    from api.main import create_app,BUILD
    from api.server_loop import SERVER_LOOP
    from coach import knowledge
    knowledge.prepare()
    samples(work)
    app=create_app(work/"pc.sqlite3")
    app.state.quota15=b
    if not live:
        app.state.mock15=httpx.MockTransport(rehearsal)
        quota.approve(b,"matrix")
    failed=False
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        server=uvicorn.Server(uvicorn.Config(app,log_level="error",access_log=False,loop=SERVER_LOOP))
        thread=Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
        thread.start()
        try:
            start=time.monotonic()
            while not server.started:
                if not thread.is_alive() or time.monotonic()-start>15:
                    return 1
                time.sleep(.04)
            for case in cases:
                app.state.matrix15=case
                if case=="G6" and not prior(b,"G5",live):
                    print("G6 BLOCKED G5")
                    failed=True
                    continue
                env={k:v for k,v in os.environ.items() if k.upper() in {"PATH","PATHEXT","WINDIR","SYSTEMROOT",
                     "SYSTEMDRIVE","TEMP","TMP","USERPROFILE","HOMEDRIVE","HOMEPATH","COMSPEC","APPDATA",
                     "LOCALAPPDATA","PROGRAMFILES","PROGRAMFILES(X86)","PROGRAMDATA"}}
                proc=subprocess.run(["node","frontend/live15.cjs",f"http://127.0.0.1:{sock.getsockname()[1]}",
                    str(work),case,question if question and case=="G1" else QUESTIONS.get(case,"")],env=env,cwd=ROOT,capture_output=True,timeout=95)
                item=receipt(b,case,json.loads(proc.stdout),live) if not proc.returncode else dict(case=case,status="FAIL",reason="browser")
                item.update(mode="live" if live else "mock",sha=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                            frontend=sha256((BUILD/"index.html").read_bytes()).hexdigest())
                (work/(case+".json")).write_text(json.dumps(item,indent=2),"utf8")
                print(case,item["mode"],item["status"],item.get("reason") or item.get("audit",{}).get("reason"),flush=True)
                if item["status"]!="PASS":
                    failed=True
                    if live:
                        break
        finally:
            server.should_exit=True
            thread.join(timeout=15)
            failed=failed or thread.is_alive()
    return int(failed)


def prior(b:Budget,case:str,live:bool) -> bool:
    entry=teacher15.matrix_entry(b,case)
    return bool(entry and entry.verified(mock=not live)
                and entry.row["epoch"]==quota.report(b,"matrix")["epoch"])


def diagnostics(b:Budget) -> dict[str,dict[str,str]]:
    """Describe stored decisions only. Never infer the missing text of a rejection."""
    sent=quota.report(b,"matrix")["cases"]
    categories=("level_vocabulary","level_shape","listener_assumption","uncertain_match","level_direction",
                "level_mismatch","signal_content","level_topic","selection_gesture","selection_visibility","selection_source","midi_audio",
                "unmeasured_masking","unmeasured_frequency","midi_contrast","simplify_length","drum_target","unrelated_action",
                "cross_field_drum_target","cross_field_unrelated_action",
                "length","private","characters","instruction","assumption")
    gates=("scope","claim","repeated","schema","hypothesis","grounding")
    result={}
    for case in quota.CASES:
        if case not in sent:
            result[case]={"status":"not_sent"}
            continue
        entry=teacher15.matrix_entry(b,case)
        if not entry:
            result[case]={"status":"unverified"}
            continue
        a=entry.audit
        if entry.row["state"]=="held":
            result[case]={"status":"held"}
            if a.get("http")==400:
                code=a.get("http_category")
                result[case].update(http=400,http_category=code if code in teacher15.HTTP_CATEGORIES else "unknown")
        elif a.get("reason")=="format":
            gate=a.get("gate")
            item={"status":"rejected","gate":gate if gate in gates else "unknown"}
            if gate in ("scope","claim"):
                name,idx=a.get("field_name"),a.get("field")
                matched=(type(idx) is int and 0<=idx<len(teacher15.FIELDS)
                         and teacher15.FIELDS[idx]==name)
                category=a.get("category")
                item.update(field=name if matched else "unknown",
                            category=category if category in categories else "unknown")
                if matched and category=="level_vocabulary":
                    detail=a.get("vocabulary_class")
                    item["vocabulary_class"]=detail if detail in teacher15.VOCABULARY_CLASSES else "unknown"
                rule=a.get("rule")
                if (matched and category in ("level_vocabulary","level_shape")
                        and isinstance(rule,str) and rule in teacher15.LEVEL_RULES):
                    item["rule"]=rule
                if matched and category=="midi_audio" and isinstance(rule,str) and rule in teacher15.MIDI_RULES:
                    item["rule"]=rule
            result[case]=item
        else:
            # Even a stored lesson may be on an earlier build. This is not a DOM check.
            result[case]={"status":"recorded" if a.get("applied")==list(teacher15.FIELDS) else "unverified"}
    return result


def main() -> int:
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group()
    for flag in ("report","diagnostics","preflight","dry-run","run","resume"):
        mode.add_argument("--"+flag,action="store_true")
    parser.add_argument("--cases",nargs="+",choices=quota.CASES)
    parser.add_argument("--g1-question",help="Public practice question typed locally into the regular Studio field")
    args=parser.parse_args()
    b=Budget(LIBRARY)
    if args.diagnostics:
        print(json.dumps(diagnostics(b),indent=2))
        return 0
    live=args.run or args.resume
    if not args.dry_run:
        state=quota.report(b,"matrix")
        print({k:v for k,v in state.items() if k!="epoch"})
        if not args.preflight and not live:
            return 0
        result=asyncio.run(teacher15.metadata())
        print("metadata",result)
        if result!="ready" or not state["active"] or not state["remaining"]:
            print("BLOCKED", "permission" if not state["active"] else "model or budget")
            return 2
        if args.preflight:
            return 0
        if state["count"] and not args.resume:
            print("Use --resume for unsent cases")
            return 2
    else:
        os.environ.pop("GEMINI_API_KEY",None)
    work=ROOT/".local-grading/v15"/("live-" if live else "dry-")
    work=work.with_name(work.name+str(time.time_ns()))
    work.mkdir(parents=True)
    print(work.name,flush=True)
    os.environ.update(DAW_KB=str(work/"kb"),DAW_LIBRARY=str(work/"pc.sqlite3"),DAW_DISABLE_LOCAL_MODEL="1",
        DAW_RETRIEVAL="fts",DAW_GRAPH12="0",DAW_AGENT12="0",DAW_OPEN_BROWSER="0")
    if not live:
        b=Budget(work/"matrix.db")
    cases=[x for x in quota.CASES if x in (args.cases or quota.CASES) and (not live or x not in state["cases"])]
    if live:
        cases=cases[:state["remaining"]]
    if not cases:
        print("No unsent case")
        return 2
    return run(work,b,live,cases,args.g1_question or "")


if __name__=="__main__":
    raise SystemExit(main())
