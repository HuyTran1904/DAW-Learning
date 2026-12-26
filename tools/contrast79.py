"""Open 60-case comparison, separated from all corpus and sealed controls."""
from collections import Counter
from math import ceil
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import csv
import os
import random
from api.coaching import coach,Question
from coach.runtime40 import MODELS
from coach.tutor import LocalOllama
from coach.guidance71 import PROMPT
from coach.rubric75 import compare,decode,GOOD
from coach.review76 import guide
from tests.test_rubric75 import example
from .store59 import data

INTENT=[
 ("Kể em nghe lý do xếp loop này",False),("Nói mình nghe tại sao chọn vòng này với",False),
 ("Cho em nghe lại loop này với",True),("Bật lại vòng này giúp em",True),
 ("Kể tôi nghe vì sao xếp vòng hợp âm này",False),("Nói em nghe lý do chọn loop này",False),
 ("Cho tôi nghe lại vòng này",True),("Bật lại vòng hợp âm này với",True),
 ("Kể mình nghe tại sao xếp vòng này",False),("Cho nghe lại loop này dùm mình",True),
 ("Nói tôi nghe vì sao chọn loop này",False),("Bật lại loop này giúp em",True),
 ("Kể em nghe vì sao chọn vòng này với",False),("Cho em nghe lại vòng hợp âm này",True),
 ("Nói mình nghe lý do xếp vòng này",False),("Cho mình nghe lại loop này",True),
 ("Đừng giảm 6 BPM nhé",False),("Làm ơn đừng bật lại vòng này",False),
 ("Đừng tăng 3 BPM, chỉ phát lại",True),("Bạn đừng chuyển sang Đô trưởng",False)]
LESSONS=[
 ("Hợp âm F9 gồm nốt nào?","mt-jazzchordbasics"),("B♭9 gồm những nốt gì?","mt-jazzchordbasics"),
 ("Nốt trong hợp âm E9 là gì?","mt-jazzchordbasics"),("Hợp âm A9 có những nốt nào?","mt-jazzchordbasics"),
 ("Cách dùng Fruity Delay 3 trong FL?","fl-delay3"),("Fruity Convolver trong FL có cần IR?","fl-convolver"),
 ("Giải thích Fruity Phaser trong FL","fl-phaser"),("Cách dùng Fruity Reeverb 2 trong FL?","fl-verb2"),
 ("Piano roll của FL có Strum để làm gì?","fl-strum"),("FPC trong FL có pad trống không?","fl-fpc"),
 ("Làm sao tạo automation clip trong FL?","fl-automation"),("Cách chọn preset FLEX trong FL?","fl-flex"),
 ("Tạo time markers trên Playlist của FL như thế nào?","fl-playlist"),("Mono với Utility của Ableton Live ở đâu?","live-utility"),
 ("Fruity Soft Clipper giới hạn đỉnh như thế nào?","fl-clipper"),("Chia sẻ .mid qua FL thì làm sao?","fl-midi-export"),
 ("FL Studio 2072 dùng plugin nào?","-"),("Mix của em có bao nhiêu dBTP?","-"),
 ("FL Studio hoặc Cubase để chỉnh tempo?","-"),("Bài của mình đạt bao nhiêu LUFS?","-")]
REVIEWS=[("voices",a,b) for a,b in [(12,0),(0,12),(-1,0),(0,1),(2,2),(0,0),(5,1)]]+[
 ("hats",a,b) for a,b in [(-1,0),(0,-1),(90,0),(0,90),(-1,-1),(0,0)]]+[
 ("hook",a,b) for a,b in [(240,0),(0,240),(-60,0),(120,120),(0,0),(30,60),(120,30)]]


class Lost(LocalOllama):
    def _request(self,path:str,body:dict|None=None)->dict:
        raise TimeoutError()


def run(out:Path)->None:
    frozen=data([INTENT,LESSONS,REVIEWS,PROMPT])
    digest=sha256(frozen).hexdigest()
    if digest!="8ff1c2c41252fa653595d7a6154559aaec67f9fbeeeada8961ff02e36e11ed44":
        raise ValueError("changed controls")
    (out/"controls.json").write_bytes(frozen)
    start=coach(Question(question="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")).conversation
    assert start and start.composition and len(INTENT)==len(LESSONS)==len(REVIEWS)==20
    results=[]
    baseline=[]
    for mode in "ABCD":
        client=(Lost if mode=="D" else LocalOllama)(cpu_only=True)
        local=mode!="A"
        model=MODELS[int(mode!="B")]
        for i in range(60):
            begin=perf_counter()
            if i<40:
                intent=i<20
                text,expected=INTENT[i] if intent else LESSONS[i-20]
                answer=coach(Question(question=text,conversation=start if intent else None,local=local,
                    guided=True,device="cpu",model=model,daw="FL Studio"),client=client)
                audit=answer.inference
                refs=[s.id.split(":")[0] for s in answer.sources]
                if intent:
                    good=answer.conversation==start and bool(answer.clips)==expected and answer.scope!="missing"
                elif expected=="-":
                    good=not refs and not answer.clips and answer.scope=="missing"
                else:
                    good=bool(refs and refs[0]==expected)
                response=[answer.summary,answer.explanation,answer.reflection,answer.verify,refs,bool(answer.clips)]
                task="intent" if intent else "teaching"
                eligible=i%20<16
            else:
                task="review"
                eligible=True
                kind,a,b=REVIEWS[i-40]
                rows=compare(kind,decode(example(kind,a)),decode(example(kind,b)))
                rev=sha256(data([m.model_dump() for m in rows])).hexdigest()[:20]
                audit,k,explanation=guide(kind,rows,rev,GOOD[kind],"MIDI, bài có mốc. Không kết luận mix.",local,i%2==0,client,model)
                text=kind+" "+rev
                selected=next(r for r in rows if r.id==k)
                expected=1 if kind=="hats" and b else abs(b)
                good=abs(selected.b)==expected and (b==0 or selected.bar==(3 if kind=="voices" else 4))
                response=[selected.detail,explanation,selected.check]
            record=dict(mode=mode,i=i,task=task,eligible=eligible,good=good,text=text,response=response,
                ms=round((perf_counter()-begin)*1000,2),trace=audit.model_dump())
            results.append(record)
            if mode=="A":baseline.append(record)
            with (out/"turns.jsonl").open("ab") as f:
                f.write(data(record)+b"\n")
        print(mode,len(results),flush=True)
    if len(results)!=240:
        raise ValueError("incomplete comparison")
    def timings(items:list[dict],cold:bool)->dict:
        times=sorted(r["trace"]["elapsed_ms"] for r in items if r["trace"]["calls"] and
                     (r["trace"]["load_ms"]>=1000)==cold)
        n=len(times)
        return dict(n=n,p50=times[ceil(.5*n)-1],p95=times[ceil(.95*n)-1]) if n else dict(n=0)
    report={}
    for mode in "ABCD":
        for task in ("intent","teaching","review"):
            items=[r for r in results if r["task"]==task and r["mode"]==mode]
            traces=[r["trace"] for r in items]
            times=sorted(r["ms"] for r in items)
            report[mode+"-"+task]=dict(n=len(items),eligible=sum(r["eligible"] for r in items),
                correct=sum(r["good"] for r in items),calls=sum(t["calls"] for t in traces),
                completed=sum(t["completed"] for t in traces),valid=sum(t["valid"] for t in traces),
                status=Counter(t["status"] for t in traces),fixed=sum(r["good"] and not baseline[r["i"]]["good"] for r in items),
                broke=sum(not r["good"] and baseline[r["i"]]["good"] for r in items),
                changed=sum(r["response"]!=baseline[r["i"]]["response"] for r in items),
                p50=times[9],p95=times[18],cold=timings(items,True),warm=timings(items,False))
    (out/"comparison.json").write_bytes(data(dict(digest=digest,report=report,
        traces=sha256((out/"turns.jsonl").read_bytes()).hexdigest())))
    random.Random(5001).shuffle(results)
    with (out/"blind.csv").open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(["case","order","question","response","evidence","correct","clear","repeatable","serious","notes"])
        for i,r in enumerate(results):
            w.writerow([r["i"],i,r["text"],str(r["response"]),"","","","","",""])
    (out/"blind-key.json").write_bytes(data([r["mode"] for r in results]))
    with (out/"learner-review.csv").open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(["slot","consent_digest","session_code","task","measurement","understood",
                    "self_corrected","next_session_result","limitation","reviewer_code"])
        for i in range(12):
            w.writerow([i+1,*([""]*9)])


if __name__=="__main__":
    run(Path(os.environ["DAW_RUN"]))
