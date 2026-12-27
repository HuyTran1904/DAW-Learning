"""The only PC13 trial runner. No implicit paid requests or retry."""
import argparse
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time

import httpx
from coach.budget11 import MODEL,NANO
from coach.trials13 import ORDER,SCOPE,LIBRARY,authorize,permission,report
from tools.live12 import ROOT,run_ui

QUESTIONS={
    "G1":"Trong Piano roll em muốn rút ngắn nốt cho có khoảng thở mà không xô đầu nốt, kéo chỗ nào?",
    "G2":"",
    "G3":"Dùng bàn phím gõ hi-hat, muốn chỉnh lực đánh mạnh dần và làm dịu chỗ chói bằng EQ, không đổi swing.",
}


def rehearsal(req: httpx.Request) -> httpx.Response:
    body=json.loads(req.content)
    data=json.loads(body["contents"][0]["parts"][0]["text"])
    choices=data["choices"]
    refs=[x.split("|")[0] for x in data["facts"]]
    first=choices[0].split()[1]
    check=next(x for x in choices if x.startswith("contrast ·")).split(" · ")[-1]
    result=dict(intent=first,evidence_ids=refs,hypothesis="contrast",exercise="contrast",check=check)
    return httpx.Response(200,json={"modelVersion":MODEL,"usageMetadata":{
        "promptTokenCount":100,"candidatesTokenCount":24,"thoughtsTokenCount":2,"totalTokenCount":126},
        "candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(result)}]}}]})


def main() -> int:
    parser=argparse.ArgumentParser()
    op=parser.add_mutually_exclusive_group()
    op.add_argument("--report",action="store_true")
    op.add_argument("--dry-run",action="store_true")
    op.add_argument("--run",action="store_true")
    op.add_argument("--approve-and-run",choices=["PC13-G1-G3-3calls-USD0.10"])
    args=parser.parse_args()
    if args.report:
        print(json.dumps(report()))
        return 0
    live=bool(args.run or args.approve_and_run)
    os.environ["DAW_LESSON13"]="1"
    codes=list(ORDER)
    if live:
        if (os.getenv("CI") or os.getenv("PYTEST_CURRENT_TEST") or os.getenv("DAW_RUN") or
            os.getenv("DAW_LIBRARY") and Path(os.environ["DAW_LIBRARY"]).resolve()!=LIBRARY.resolve()):
            print("BLOCKED environment")
            return 2
        if args.approve_and_run:
            if not LIBRARY.with_name(LIBRARY.name+".coach11.sqlite3").is_file():
                print("BLOCKED ledger")
                return 2
            try:
                authorize(LIBRARY,3,NANO//10)
            except ValueError:
                print("BLOCKED consent")
                return 2
        os.environ["DAW_LIVE13"]=SCOPE
        if reason:=permission():
            print("BLOCKED",reason)
            return 2
        limit=report()
        codes=[c for c in codes if c not in limit["cases"]][:limit["remaining"]]
    else:
        os.environ.pop("GEMINI_API_KEY",None)
    out=ROOT/".local-grading/v13/receipts"/str(time.time_ns())
    out.mkdir(parents=True)
    failed=False
    with TemporaryDirectory(prefix="pc13-") as work:
        os.environ.update(DAW_KB=str(Path(work)/"kb"),DAW_DISABLE_LOCAL_MODEL="1",DAW_RETRIEVAL="fts")
        from coach import knowledge
        knowledge.prepare()
        for case in codes:
            os.environ["DAW_GRAPH12"]=os.environ["DAW_AGENT12"]="1" if case=="G3" else "0"
            expected=""
            for mode in (["mock","live"] if live else ["mock"]):
                folder=Path(work)/(case+mode)
                item=run_ui(case,folder,expected)
                (out/f"{case}-{mode}.json").write_text(json.dumps(item,indent=2),encoding="utf8")
                for image in folder.glob("*.png"):
                    (out/f"{case}-{mode}.png").write_bytes(image.read_bytes())
                print(case,mode,item["status"],item.get("reason",""),flush=True)
                if item["status"]!="PASS" or not item.get("digest"):
                    failed=True
                    if live:
                        return 1
                    break
                expected=item["digest"]
    return int(failed)


if __name__=="__main__":
    raise SystemExit(main())
