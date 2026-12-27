"""The only PC14 trial runner. No implicit paid requests or retry."""
import argparse
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time

import httpx
from coach.budget11 import MODEL,NANO
from coach.trials14 import ORDER,SCOPE,LIBRARY,authorize,permission,report
from tools.live12 import ROOT,run_ui

from coach.teaching14 import Packet, example

QUESTIONS={
    "H1":"Tăng lên 100 BPM ổn ko?",
    "H2":"Tăng độ dài nốt và giảm velocity trong Piano roll.",
    "H3":"Nén bass theo kick nhưng không dùng Fruity Limiter.",
    "H4":"",
    "H5":"Đo đỉnh phổ chi tiết",
    "H6":"Chưa có WAV, đo chính xác RMS được không?",
}
LOCAL={"H1","H3","H6"}


def tones(folder: Path) -> None:
    import numpy as np
    import soundfile as sf
    t=np.arange(96000)/48000
    for name,gain in (("A",.2),("B",.15)):
        sf.write(folder/(name+".wav"),gain*np.sin(2*np.pi*440*t),48000,subtype="PCM_24")


def rehearsal(req: httpx.Request) -> httpx.Response:
    body=json.loads(req.content)
    packet=Packet.model_validate_json(body["contents"][0]["parts"][0]["text"])
    result=example(packet)
    return httpx.Response(200,json={"modelVersion":MODEL,"usageMetadata":{
        "promptTokenCount":100,"candidatesTokenCount":24,"thoughtsTokenCount":2,"totalTokenCount":126},
        "candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(result)}]}}]})


def main() -> int:
    parser=argparse.ArgumentParser()
    op=parser.add_mutually_exclusive_group()
    op.add_argument("--report",action="store_true")
    op.add_argument("--dry-run",action="store_true")
    op.add_argument("--run",action="store_true")
    op.add_argument("--approve-and-run",choices=["PC14-H1-H6-6calls-USD0.10"])
    args=parser.parse_args()
    if args.report:
        print(json.dumps(report()))
        return 0
    live=bool(args.run or args.approve_and_run)
    os.environ.update(DAW_LESSON13="0",DAW_LESSON14="1",DAW_OPEN_BROWSER="0")
    codes=list(ORDER)
    if live:
        if (os.getenv("CI") or os.getenv("PYTEST_CURRENT_TEST") or os.getenv("DAW_RUN") or
            os.getenv("DAW_LIBRARY") and Path(os.environ["DAW_LIBRARY"]).resolve()!=LIBRARY.resolve()):
            print("BLOCKED environment")
            return 2
        import subprocess
        if subprocess.check_output(["git","status","--porcelain","--","api","coach","tools","frontend"],cwd=ROOT):
            print("BLOCKED unlocked build")
            return 2
        if args.approve_and_run:
            if not LIBRARY.with_name(LIBRARY.name+".coach11.sqlite3").is_file():
                print("BLOCKED ledger")
                return 2
            try:
                authorize(LIBRARY,6,NANO//10)
            except ValueError:
                print("BLOCKED consent")
                return 2
        os.environ["DAW_LIVE14"]=SCOPE
        if reason:=permission():
            print("BLOCKED",reason)
            return 2
        limit=report()
        paid=[c for c in codes if c not in LOCAL and c not in limit["cases"]][:limit["remaining"]]
        codes=[c for c in codes if c in LOCAL or c in paid]
    else:
        os.environ.pop("GEMINI_API_KEY",None)
    out=ROOT/".local-grading/v14/receipts"/str(time.time_ns())
    out.mkdir(parents=True)
    failed=False
    with TemporaryDirectory(prefix="pc14-") as work:
        os.environ.update(DAW_KB=str(Path(work)/"kb"),DAW_DISABLE_LOCAL_MODEL="1",DAW_RETRIEVAL="fts")
        from coach import knowledge
        knowledge.prepare()
        for case in codes:
            os.environ["DAW_GRAPH12"]=os.environ["DAW_AGENT12"]="1" if case=="H2" else "0"
            expected=""
            for mode in (["mock","live"] if live and case not in LOCAL else ["mock"]):
                folder=Path(work)/(case+mode)
                item=run_ui(case,folder,expected)
                item["ledger"]=report() if live else {"live":False}
                (out/f"{case}-{mode}.json").write_text(json.dumps(item,indent=2),encoding="utf8")
                for image in folder.glob("*.png"):
                    (out/f"{case}-{mode}.png").write_bytes(image.read_bytes())
                print(case,mode,item["status"],item.get("reason",""),flush=True)
                if case in LOCAL and item["status"]=="LOCAL":
                    continue
                if item["status"]!="PASS" or not item.get("digest"):
                    failed=True
                    if live:
                        return 1
                    break
                expected=item["digest"]
    return int(failed)


if __name__=="__main__":
    raise SystemExit(main())
