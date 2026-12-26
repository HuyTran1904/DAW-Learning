"""Choose a listening task by identifier. Measurements and all numbers stay authoritative."""
from coach.guidance71 import Inference,select
from coach.rubric75 import Finding,Goal
from coach.runtime40 import memory
from coach.tutor import LocalOllama

MODEL="qwen3:4b-instruct-2507-q4_K_M"
WHY={
    "voices":"Khi các nốt khác giữ nguyên, quãng đi của bè trên có thể làm chỗ nối nổi bật hơn.",
    "hats":"Hai nhát nằm sát nhau có thể khiến cuối ô nghe gấp hơn dù tempo vẫn giữ nguyên.",
    "hook":"Hợp âm đến trước phách mạnh có thể tạo cảm giác đẩy vào câu tiếp theo.",
}
AGAIN={
    "voices":"Hát riêng đường đi của một bè rồi nghe lại cùng bass. Thử tắt lần lượt các bè còn lại.",
    "hats":"Gõ chân theo phách, đếm các nhát giữa hai lần chân chạm đất. Thử ở tốc độ nghe chậm.",
    "hook":"Vỗ ở phách 3. Hợp âm vào trước hay cùng tiếng vỗ? Lặp ô cuối để đối chiếu.",
}


def choices(kind:Goal,rows:list[Finding],why:bool)->dict[str,tuple[str,str]]:
    def distance(r:Finding)->int:
        return abs(r.b if r.b is not None else r.a)
    worst=max(map(distance,rows))
    eligible=[r for r in rows if distance(r)==worst]
    if not worst:
        eligible=[rows[-1]]
    options={}
    for r in eligible:
        first="Đã khớp. Thử che mẫu đích và tự kiểm lại." if not worst else "Đối chiếu ô này trước."
        for suffix,method in [("listen",AGAIN[kind]),("measure",r.check)]:
            options[r.id+"-"+suffix]=(r.id,first+" "+(WHY[kind] if why else "")+" "+method)
    return options


def guide(kind:Goal,rows:list[Finding],revision:str,goal:str,limit:str,local:bool,
          why:bool,client:LocalOllama,model:str=MODEL)->tuple[Inference,str,str]:
    audit=Inference(task="review",revision=revision,requested=model if local else "")
    options=choices(kind,rows,why)
    chosen=next(iter(options))
    if local:
        if model not in (MODEL,"qwen2.5:0.5b"):
            raise ValueError("unavailable review model")
        total,avail=memory()
        if total and avail<4096:
            audit.reject("memory")
        else:
            candidates={i for i,_ in options.values()}
            facts={"goal":goal,"confidence":"MIDI đã căn theo bass, 4/4, 120 BPM, PPQ chuẩn hóa 480",
                   "limits":limit,"priority":"abs(B hoặc A) lớn nhất, 0 là đúng mục tiêu",
                   "rows":[r.model_dump(exclude={"check","detail"}) for r in rows if r.id in candidates]}
            pick=select(client,audit,facts,{k:v for k,(_,v) in options.items()},
                        "Chọn một vị trí ưu tiên và cách tự kiểm cho người mới. "+("Giải thích nguyên nhân." if why else "Ưu tiên nghe."))
            if pick and not client.cancelled:
                audit.apply("priority_and_check")
                chosen=pick
            elif pick:
                audit.reject("cancelled")
    return (audit,*options[chosen])

def explain_here(kind: Goal, item: Finding) -> str:
    value = item.b if item.b is not None else item.a
    state = "Khớp mục tiêu" if value == 0 else f"{value} {item.unit}"
    return f"Tại ô {item.bar} · {item.id} · {state}. {WHY[kind]} {item.check}"
