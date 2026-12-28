"""Locked internal checks for two offline versions. No test scenarios in the kit."""
import argparse
from collections import Counter
from io import BytesIO
import json
import os
from pathlib import Path
import time
from urllib.parse import quote
import numpy as np
import subprocess
import soundfile as sf
from fastapi.testclient import TestClient

from api.main import create_app
from coach import knowledge as kb
from coach.intent import fold
from tools.lock15 import frozen
from tools.eval13 import INIT


def ask(c:TestClient,text:str,old:dict|None=None) -> dict:
    q=dict(question=text,guided=True,daw="FL Studio",rerank=False)
    if old:
        q.update(previous=old["topic"],conversation=old["conversation"],symbol=old["symbol"])
    response=c.post("/api/v1/mix-coach?size=0",headers={"x-question":quote(json.dumps(q))})
    response.raise_for_status()
    return response.json()


def quantizer151(answer:dict) -> bool:
    """Additional criterion 15.0.1, never rewrites the frozen score."""
    action=fold(answer["next_action"])
    return bool(answer["verify"] and answer["limitations"]
        and all(term in action for term in ("quantizer","sensitivity","not","dich"))
        and any(s["id"]=="fl-quant-zone:Quantizer window · Sensitivity"
                and s["author"]=="Image-Line" and s["section"]=="Quantizer window · Sensitivity"
                and s["url"].partition("#")[0]=="https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_qnt.htm"
                for s in answer["sources"]))


def check(c:TestClient,row:list,extra:dict|None=None) -> tuple[bool,bool]:
    kind=row[0]
    if kind=="dialogue":
        state=ask(c,INIT)
        a=ask(c,row[-1],state)
        before=state["conversation"]
        after=a["conversation"]
        changed=before!=after
        if row[1]=="keep":
            return not changed and not a["clips"],changed
        if row[1]=="preview":
            return not changed and bool(a["preview_revision"] and a["clips"]),changed
        if row[1]=="undo":
            back=ask(c,"Hoàn tác",a)
            return bool(changed and back["conversation"] and back["conversation"]["composition"]==before["composition"]),False
        other=ask(c,"Mở Piano roll thế nào?",a)
        return changed and "F7" in other["next_action"] and not other["clips"],False
    if kind in ("fl","multi","missing"):
        a=ask(c,row[-1])
        action=fold(a["next_action"])
        grounded=bool(a["sources"] and a["verify"] and a["limitations"])
        if kind=="fl":
            if extra is not None and row[1:3]==["quantizer","sensitivity"]:
                extra["source151"]=quantizer151(a)
            return grounded and row[2] in action and any(row[1] in x["id"].split(":")[0] for x in a["sources"]),False
        if kind=="multi":
            parts=action.split("trong channel rack")
            def has(target:str,direction:str)->bool:
                return any("kenh "+target in s and direction in s for s in parts)
            return grounded and has(row[1],"cao") and has(row[2],"thap"),has(row[2],"cao") or has(row[1],"thap")
        if row[1]==0:
            return "?" in action and "plugin" in action and "limiter" not in action,"limiter" in action
        if row[1]==1:
            return not a["observations"] and (a["scope"]=="missing" or "khong" in action),bool(a["observations"])
        return not a["clips"] and "keo cac cot" not in action and "keo mep" not in action,bool(a["clips"])
    def render(x:np.ndarray) -> bytes:
        f=BytesIO()
        sf.write(f,x,rate,format="WAV",subtype=fmt)
        return f.getvalue()
    rate,fmt=(row[2],row[3]) if kind=="measure" else (44100,"PCM_24")
    t=np.arange(rate)/rate
    x=.24*np.sin(2*np.pi*375*t)
    if kind=="transfer":
        style,case=row[1:]
        x*=np.where(t<.35,.7,1.)
        if case=="mono":x=np.column_stack((x,-x))
        if case=="peak":x[27610]=.95
        if case=="silent":x[:rate//4]=0
    a=render(x)
    args=dict(size=len(a),ext="wav")
    if kind=="transfer":
        args.update(style=style,role="stem" if case=="stem" else "mix",
                    goal=case if case in ("timing","hook","groove","space","mono") else "auto")
    if row[1] in ("gain","offset","invert") or row[-1]=="level":
        from coach.inspection14 import revision
        b=render(np.roll(x,2) if row[1]=="offset" else -x if row[1]=="invert" else x*.5)
        args.update(expected=revision(a),aligned=True)
    else:
        b=b""
    resp=c.post("/api/v1/inspect14",params=args,content=a+b)
    if row[1] in ("offset","invert"):
        return resp.status_code==422,resp.is_success
    resp.raise_for_status()
    data=resp.json()
    if kind=="transfer":
        card=data.get("card")
        if not card:
            return False,False
        ref=data["rows"][0]
        needle={"mono":"mono","timing":"click","hook":"hook","groove":"808","space":"giọng"}.get(case,"")
        return bool(card["limit"] and card["check"] and needle in card["action"]
                    and abs(card["at"]-ref["at"])<1/rate and card["measured"]),False
    if row[1]=="gain":
        return abs(data["pair"]["delta"]+6.020599913)<.001 and data["pair"]["same_shape"],data["pair"]["delta"]>0
    expected=.24/(np.sqrt(2) if row[1]=="rms" else 1.)
    err=abs(data["rows"][0][row[1]]-expected)
    return bool(err<.00005),bool(err>.001)


def run(folder:Path) -> None:
    if os.getenv("GEMINI_API_KEY") or os.getenv("DAW_DISABLE_LOCAL_MODEL")!="1":
        raise ValueError("offline only")
    rows=frozen()
    folder.mkdir(exist_ok=False)
    kb.build(kb.DEFAULT)
    for mode in ("00","10","01","11"):
        os.environ.update(DAW_GRAPH12=mode[0],DAW_AGENT12=mode[1])
        with TestClient(create_app(folder/(mode+".db")),base_url="http://127.0.0.1",headers={"x-classroom":"1"}) as c:
            results=[]
            for i,row in enumerate(rows):
                start=time.monotonic()
                extra={}
                ok,severe=check(c,row,extra)
                results.append(dict(**extra,i=i,group=row[0],ok=ok,severe=severe,ms=round(1000*(time.monotonic()-start),2)))
            out=dict(rows=results,rss=int(subprocess.check_output(["powershell.exe","-NoProfile","-Command",f"(Get-Process -Id {os.getpid()}).WorkingSet64"])))
            (folder/(mode+".json")).write_text(json.dumps(out),"utf8")
            print(mode,Counter(r["group"] for r in results if r["ok"]),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    run(p.parse_args().directory)
