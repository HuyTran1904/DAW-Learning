"""Independent four-bar studies. No project writes, raw files or XP persistence."""
import asyncio
from coach.review76 import guide
from .review11 import study
from coach.guidance71 import Inference
from coach.tutor import LocalOllama
from base64 import b64encode
from hashlib import sha256
from fastapi import APIRouter,HTTPException,Request
from fastapi.concurrency import run_in_threadpool
from coach.rubric75 import GOOD,Goal,Finding,decode,compare,references
from coach.practice_score import Score,Note
from coach.style66 import encode
from .classroom import Model
from .mix_coach import CoachClip, Source

router=APIRouter()


class Region75(Model):
    bar:int
    clips:list[CoachClip]


from coach.gemini11 import Audit
from coach.teaching11 import TeachingPlan
from coach.agent12 import Step


from coach.course13 import Practice


class Report75(Model):
    practice13: Practice | None = None
    sources12: list[Source] = []
    trace12: list[Step] = []
    graph_generation: str = ""
    index_version: str = ""
    cloud: Audit | None = None
    lesson11: TeachingPlan | None = None
    kind:Goal
    goal:str
    revision:str
    performance:str
    priority:str
    inference:Inference|None=None
    advice:str=""
    findings:list[Finding]
    regions:list[Region75]
    limit:str


def clips(a:Score,b:Score,names:tuple[str,str],download:bool=False)->list[CoachClip]:
    return [CoachClip(name=name,wav=b64encode(wav).decode(),
                      midi=b64encode(score.midi()).decode() if download else "")
            for name,wav,score in zip(names,encode(a,b),(a,b),strict=True)]


@router.get("/studies/{kind}")
def exercise(kind:Goal)->list[CoachClip]:
    a,b=references(kind)
    return clips(a,b,("Đề bài","Mục tiêu"),True)


def region(notes:tuple[Note,...],bar:int)->Score:
    lo=(bar-1)*1920
    items=[]
    for n in notes:
        start=max(lo,n.tick)
        end=min(lo+1920,n.tick+n.length)
        if start<end:
            items.append(Note(start-lo,end-start,n.pitch,n.velocity,n.channel))
    return Score(120,1,tuple(items),(str(bar),))


def assess(kind:Goal,left:bytes,right:bytes)->Report75:
    a=decode(left)
    b=decode(right) if right else None
    findings=compare(kind,a,b)
    goal=references(kind)[1].notes
    regions=[Region75(bar=i,clips=clips(region(a,i),region(b or goal,i),("Bản A","Bản B" if b else "Đích")))
             for i in range(1,5)]
    priority=max(findings,key=lambda m:abs(m.b if m.b is not None else m.a))
    revision=sha256(kind.encode()+len(left).to_bytes(4,"big")+left+right).hexdigest()[:20]
    for row in findings:
        row.bind(kind,revision)
    # A new comparison is not necessarily a new performance. Ignore file
    # metadata and changes to A when the same B is assessed again.
    events = tuple((n.tick,n.length,n.channel,n.pitch,n.velocity) for n in (b or a))
    performance=sha256(repr(events).encode()).hexdigest()[:24]
    return Report75(kind=kind,goal=GOOD[kind],revision=revision,performance=performance,
        priority=priority.id,findings=findings,regions=regions,
        limit={"voices":"Ghép theo thứ tự cao độ từng ô kể cả đảo bè. Bước nhảy quãng tám có thể là chủ ý. Nốt cọ chưa chắc là lỗi.",
               "hats":"Nốt 42 kênh 10, ghép ±60 tick xuyên ô, tính theo ô đích, dung sai 0. Âm là sớm, dương là trễ. Chia ba có thể là chủ ý. Chưa có kênh 808 xác nhận để so với kick.",
               "hook":"Chỉ so điểm vào của phần đệm đã đánh dấu, chưa đánh giá được giọng hát. Cân mức nghe trước khi so sức hút của hook."}[kind]+
            " Sai số làm tròn tối đa nửa tick ở PPQ 480. MIDI không cho biết chất lượng mix.")


def feedback(kind:Goal,a:bytes,b:bytes,local:bool,why:bool,client:LocalOllama)->Report75:
    result=assess(kind,a,b)
    audit,selected,help_text=guide(kind,result.findings,result.revision,result.goal,result.limit,local,why,client)
    result.inference=audit
    result.advice=help_text
    result.priority=selected
    return result


@router.post("/studies/{kind}")
async def review(kind:Goal,size:int,request:Request,local:bool=False,why:bool=False,selected:str|None=None,revision:str|None=None,swing:bool=False)->Report75:
    body=await request.body()
    if not 0<size<=len(body) or max(size,len(body)-size)>524288:
        raise HTTPException(422,"Mỗi bản cần MIDI tối đa 512 KiB.")
    if selected is not None or revision is not None:
        report = await run_in_threadpool(assess,kind,body[:size],body[size:])
        if report.revision != revision:
            raise HTTPException(409,"Bản nộp đã đổi. Chọn lại vị trí.")
        item = next((r for r in report.findings if r.id == selected), None)
        if item is None or not why:
            raise HTTPException(422,"Vị trí không thuộc báo cáo.")
        from coach.review76 import explain_here
        report.advice = explain_here(kind,item)
        report.inference = Inference(task="review",revision=report.revision,requested="")
        if swing and report.kind=="hats":
            for row in report.findings:
                row.bind(kind,report.revision,True)
        if not local:
            await study(request,report,item.id,True,swing)
        return report
    client=LocalOllama(cpu_only=True)
    async def watch()->None:
        while not client.cancelled:
            if (await request.receive())["type"]=="http.disconnect":
                client.cancel()
                return
    monitor=asyncio.create_task(watch())
    try:
        report=await run_in_threadpool(feedback,kind,body[:size],body[size:],local,why,client)
        monitor.cancel()
        await asyncio.gather(monitor,return_exceptions=True)
        if swing and report.kind=="hats":
            for row in report.findings:
                row.bind(kind,report.revision,True)
        if not local:
            await study(request,report,report.priority,why,swing)
        return report
    except ValueError as exc:
        raise HTTPException(422,"Chưa đủ dữ liệu. "+str(exc)) from exc

    finally:
        client.cancel()
        monitor.cancel()
        await asyncio.gather(monitor,return_exceptions=True)
