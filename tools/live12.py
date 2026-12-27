"""Opt-in, single attempt per case through the loopback product and headless Edge."""
import argparse
import asyncio
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import socket
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
import time

import httpx
import uvicorn
from coach.budget11 import Budget, HOLD, NANO, MODEL, Settings
from coach.trials12 import LIBRARY, ORDER, ROOT, Trial, metadata, permission

OUT=ROOT/".local-grading/v12/receipts"
QUESTIONS={
    "L1":"Trong FL khi mình mute bass ở đoạn dạo thì đầu kick nghe rõ hơn, vì đâu vậy?",
    "L2":"",
    "L3":"Em muốn giữ độ nhún hi-hat nhưng cần đầu kick rõ hơn khi bass vào trong FL, em thử ra sao?",
}


def fixtures(folder: Path, modern: bool=False) -> None:
    from coach.rubric75 import references
    score=references("hats")[1]
    edits=(("A",240,-17),("B",2160,38)) if modern else (("A",240,30),("B",2160,-24))
    for slot,at,delta in edits:
        notes=tuple(replace(n,tick=at+delta) if n.pitch==42 and n.tick==at else n for n in score.notes)
        if sum(x!=y for x,y in zip(score.notes,notes))!=1:
            raise ValueError("fixture")
        (folder/(slot+".mid")).write_bytes(replace(score,notes=notes).midi())


def rehearsal(req: httpx.Request) -> httpx.Response:
    body=json.loads(req.content)
    context=json.loads(body["contents"][0]["parts"][0]["text"])
    ids=[f.split("|")[0] for f in context["facts"]]
    if any(k in context for k in ("clips","notes","path","samples","waveform")):
        raise ValueError("payload")
    choice=dict(method="compare",check="Bạn nghe thấy gì khi so hai bản?",evidence_ids=ids)
    return httpx.Response(200,json={"modelVersion":MODEL,"usageMetadata":{
        "promptTokenCount":100,"candidatesTokenCount":24,"thoughtsTokenCount":2,"totalTokenCount":126},
        "candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(choice)}]}}]})


def report() -> dict:
    ledger=Budget(LIBRARY)
    if not ledger.file.is_file():
        return {"ledger":"absent","consent":False,"auto_calls":0,"held":0,"remaining":3}
    status=ledger.status()
    return {"ledger":"existing","consent":status["provider"]=="gemini",
            "usage":status["measured"],"monthly_held":status["held"],"available":status["available"],**ledger.trials()}


def run_ui(case: str, folder: Path, expected: str="") -> dict:
    from api.main import create_app,BUILD
    pc14=case in {"H1","H2","H3","H4","H5","H6"}
    modern=pc14 or case in {"G1","G2","G3"}
    if pc14:
        from tools.live14 import rehearsal as mock13, QUESTIONS as inputs, tones, LOCAL
        from coach.trials14 import permission as check, Trial14 as campaign, VERSION
        from coach.trials12 import model_available as available
    elif modern:
        from tools.live13 import rehearsal as mock13, QUESTIONS as inputs
        from coach.trials13 import permission as check, Trial13 as campaign, VERSION
        from coach.trials12 import model_available as available
    else:
        mock13,inputs,check,campaign,available=rehearsal,QUESTIONS,permission,Trial,metadata
    live=bool(expected)
    folder.mkdir(parents=True,exist_ok=True)
    trial_db=folder/"trial.sqlite3"
    ledger=LIBRARY if live else trial_db
    if live:
        if check() or not asyncio.run(available()):
            return dict(status="BLOCKED",reason="metadata")
        settings=Budget(ledger).status()
    else:
        settings=Budget(ledger).status(Settings(provider="gemini",consent=True))
    if modern and not live:
        if pc14:
            from coach.trials14 import authorize
            authorize(ledger,6,NANO//10)
        else:
            from coach.trials13 import authorize
            authorize(ledger,3,NANO//10)
    trial=campaign(case,settings["epoch"],expected,None if live else httpx.MockTransport(mock13))
    app=create_app(trial_db)
    app.state.library11=ledger
    app.state.trial12=trial
    if case in ("L2","G2","H4"):
        fixtures(folder,modern)
    if case=="H5":
        tones(folder)
    mode="live" if live else "mock"
    receipt=dict(case=case,mode=mode,time=datetime.now(timezone.utc).isoformat(),
                 sha=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                 build=sha256((BUILD/"index.html").read_bytes()).hexdigest(),status="FAIL")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        server=uvicorn.Server(uvicorn.Config(app,log_level="critical",access_log=False))
        thread=Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
        thread.start()
        try:
            until=time.monotonic()+10
            while not server.started and time.monotonic()<until:
                time.sleep(.04)
            env={k:v for k,v in os.environ.items() if k.upper() in {
                "PATH","SYSTEMROOT","TEMP","TMP","USERPROFILE","LOCALAPPDATA","PROGRAMFILES",
                "PROGRAMFILES(X86)","PROGRAMDATA","APPDATA","COMSPEC","WINDIR"}}
            proc=subprocess.run(["node","frontend/live12.cjs",f"http://127.0.0.1:{sock.getsockname()[1]}",
                case,str(folder),mode,inputs[case]],env=env,cwd=ROOT,timeout=95,
                capture_output=True,text=True,encoding="utf8",errors="replace")
            if proc.returncode==0 and pc14 and case in LOCAL and not trial.result:
                dom=json.loads(proc.stdout)
                if dom=={"dom":True,"calls":0}:
                    receipt.update(dom,status="LOCAL")
            elif proc.returncode==0 and trial.result:
                dom=json.loads(proc.stdout)
                valid=case not in ("L2","G2","H4") or (trial.check and trial.identifier=="b2-grid" and
                    dom.get("check")==trial.check and dom.get("revision")==trial.result["revision"])
                if (valid and dom["id"]==trial.result["request_id"] and dom["dom"]
                        and trial.result["status"]==("applied" if live else "simulated")
                        and trial.result["applied"] and trial.result["calls"]==1):
                    dom["finding"]=trial.identifier
                    receipt.update(dom,status="PASS")
            else:
                import re
                location=re.search(r"HTTP-[AB]-\d+|live12.cjs:\d+",proc.stderr)
                receipt["reason"]=location[0] if location else "browser"
        except (ValueError,KeyError,subprocess.TimeoutExpired,OSError):
            receipt["reason"]="runtime"
        finally:
            server.should_exit=True
            thread.join(6)
    if modern:
        receipt.update(prompt_version=VERSION,campaign="pc14" if pc14 else "pc13")
    receipt.update(audit=trial.result,digest=trial.digest)
    return receipt


def execute(run: bool, case: str, resume: bool) -> int:
    print(json.dumps(report()),flush=True)
    if run and (reason:=permission()):
        print("BLOCKED",reason)
        return 2
    OUT.mkdir(parents=True,exist_ok=True)
    if run and not case and not resume:
        print("BLOCKED select --case or --resume")
        return 2
    selected=[case] if case else list(ORDER)
    failed=False
    with TemporaryDirectory(prefix="daw-test-") as work:
        base=Path(work)
        os.environ["DAW_KB"]=str(base/"kb")
        os.environ["DAW_DISABLE_LOCAL_MODEL"]="1"
        os.environ["DAW_RETRIEVAL"]="fts"
        from coach import knowledge
        knowledge.prepare()
        if run:
            trials=Budget(LIBRARY).trials()
            pending=[c for c in ORDER if c not in trials["cases"]][:trials["remaining"]]
            if case and case not in pending:
                print("BLOCKED duplicate or reserved priority")
                return 2
            selected=[c for c in selected if c in pending]
            if not selected:
                print("No unsent cases")
                return 2
        for code in selected:
            os.environ["DAW_GRAPH12"]=os.environ["DAW_AGENT12"]="1" if code=="L3" else "0"
            dry=run_ui(code,base/(code+"-mock"))
            records=[dry]
            if run and dry["status"]=="PASS" and dry["digest"]:
                print(code, MODEL, "input: practice question and approved evidence, maximum USD",HOLD/NANO,flush=True)
                records.append(run_ui(code,base/(code+"-live"),dry["digest"]))
            for item in records:
                stamp=time.time_ns()
                name=f"{code}-{item.get('mode','blocked')}-{stamp}.json"
                (OUT/name).write_text(json.dumps(item,ensure_ascii=False,indent=2),encoding="utf8")
                print(name,item["status"],item.get("reason",""),flush=True)
                failed|=item["status"]!="PASS"
    return int(failed)


def main() -> int:
    parser=argparse.ArgumentParser()
    op=parser.add_mutually_exclusive_group()
    op.add_argument("--run",action="store_true")
    op.add_argument("--dry-run",action="store_true")
    op.add_argument("--report",action="store_true")
    parser.add_argument("--case",choices=ORDER)
    parser.add_argument("--resume",action="store_true")
    args=parser.parse_args()
    if args.report:
        print(json.dumps(report()))
        return 0
    return execute(args.run,args.case,args.resume)


if __name__=="__main__":
    raise SystemExit(main())
