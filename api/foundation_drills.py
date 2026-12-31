"""Deterministic tasks. Only a learner's explicit response can earn technical credit."""
from typing import Literal
from fastapi import APIRouter
from pydantic import Field
from .classroom import Model
from .foundation import ListeningExample, line, note

router = APIRouter(prefix="/foundation")
Skill = Literal["ear","grid","interval","scale","chord","repair"]
LESSON = dict(ear="F01.06",grid="F01.03",interval="F02.04",scale="F02.06",chord="F03.02",repair="F02.09")
NAMES = "Đô Đô♯ Rê Mi♭ Mi Fa Fa♯ Sol Sol♯ La Si♭ Si".split()
MAJOR = [2,2,1,2,2,2,1]
MINOR = [2,1,2,2,1,2,2]
TONICS = [60,55,62,65,57,64,58]
DEGREES = [0,2,4,5,7,9,11]


class DrillSpec(Model):
    skill: Skill
    seed: int = Field(ge=0, le=999999)


class DrillPrompt(Model):
    spellings: list[str]
    lesson: str
    task: str
    hints: list[str]
    sounds: list[ListeningExample]
    anchor: int


class DrillAnswer(DrillSpec):
    application_bar: int = Field(default=0, ge=0, le=16)
    values: list[int] = Field(max_length=24)
    other: list[int] = Field(default=[],max_length=8)
    hint: int = Field(ge=0,le=2)
    listening: Literal["pending","heard","device","unsure"]


class DrillFeedback(Model):
    code: str
    detail: str


def name(n: int) -> str:
    return NAMES[n%12]


def grid(seed: int) -> list[int]:
    pattern = [0]*16
    pattern[0],pattern[3+seed%5],pattern[10+seed%4] = 2,1,2
    return pattern


def interval(seed: int) -> tuple[int,int,int,str]:
    # natural letter origins, explicit diatonic spelling of the target
    root = [60,62,65,67,69,64][seed%6]
    delta = [4,4,-3,7,-5,3,5][seed%7]
    return root,delta,{4:1,-3:2,7:3,-5:4,3:2,5:4}[delta],{
        4:"ba trưởng",-3:"ba thứ",7:"năm đúng",-5:"bốn đúng",3:"ba thứ",5:"bốn đúng"}[delta]


def repair(seed: int) -> tuple[list[int],int]:
    root = TONICS[seed%7]
    return [root+i for i in [0,2,4,7]],1+seed%3


def target(seed: int) -> tuple[int,int]:
    return (seed*5+2)%16, (-1 if seed%2 else 1)


def rhythm(position: int, shift: int, label: str) -> ListeningExample:
    notes = [note(36,i,track="Kick",velocity=75 if i%4==0 else 50) for i in range(16)]
    notes += [note(39,i+(shift/4 if i==position else 0),track="Clap") for i in range(16)]
    return ListeningExample(label=label,notes=notes,beats=16,bpm=106)


@router.post("/task")
def task(item: DrillSpec) -> DrillPrompt:
    s,k = item.seed,item.skill
    root = TONICS[s%7]
    sounds = []
    if k=="ear":
        pos, shift = target(s)
        sounds = [rhythm(pos,0,"A"),rhythm(pos,shift,"B")]
        goal = "B có một tiếng vỗ rời khỏi trống. Chọn ô và phách gốc của nó trong A. Mỗi ô có bốn phách."
        hints = ["Đếm từ tiếng trầm mạnh. Tìm chỗ tiếng vỗ tách đôi với tiếng trầm.",f"Nghe lại ô {pos//4+1}. Gõ bốn phách theo A."]
    elif k=="grid":
        pattern = grid(s)
        goal = "Đặt ba nốt trên 16 bước. Mỗi lần bấm đổi nghỉ → 1 → 2 → nghỉ. Số là độ dài tính bằng bước."
        hints = ["Mỗi cụm bốn bước là một phách. Chừa trống phần đuôi.", "Vị trí và độ dài · "+", ".join(f"{i+1} dài {n}" for i,n in enumerate(pattern) if n)]
        sounds = [ListeningExample(label="Mẫu",beats=4,bpm=74,notes=[note(60,i/4,n/4) for i,n in enumerate(pattern) if n])]
        goal += " " + hints[1]
    elif k=="interval":
        root,delta,_,quality = interval(s)
        goal = f"Từ {name(root)} (MIDI {root}), tìm nốt {'lên' if delta>0 else 'xuống'} một quãng {quality}. Chọn phím, hướng, độ rộng và tên nốt đích."
        sounds = [line("Gốc",[root])]
        hints = ["Đếm tên cả nốt đầu và đích, rồi đếm số lần sang phím kề nhau.",f"Đi {abs(delta)} bán âm. Tên chữ cái phải đúng dù phím đen có hai tên."]
    elif k=="scale":
        minor = s%2==1
        goal = f"Từ {name(root)}, dựng {'thứ tự nhiên' if minor else 'trưởng'} bằng 7 bước. Mỗi bước ghi số bán âm."
        hints = ["Hai lần sang phím kề nhau là một cung.", "Thử đếm "+" ".join(map(str,MINOR if minor else MAJOR))]
        sounds = [line("Âm chủ",[root])]
    elif k=="chord":
        inv = s%3
        goal = f"Dựng bậc ii trong {name(root)} trưởng. "+["Đảo một, nốt ba ở đáy.","Tự chọn cách xếp.","Đảo hai, nốt năm ở đáy."][inv]
        goal += " Chọn gốc. Sau đó dựng hợp âm khác trong giọng, giữ ít nhất một phím chung ở đúng cao độ."
        sounds = [line("Âm chủ",[root])]
        hints = ["Đếm từ bậc hai, lấy cách bậc hai lần. Bass là tiếng thấp nhất.",f"Gốc {name(root+2)}. Lên ba rồi bốn bán âm. Thử nối với bậc IV."]
    else:
        original,wrong = repair(s)
        error = original.copy()
        error[wrong]+=1
        goal = f"Đề yêu cầu bậc 1–2–3–5 trong {name(root)} trưởng. Một nốt cao hơn một bán âm. Khoanh vị trí, thay nốt đó và nghe lại."
        sounds = [line("A · tìm lỗi",error)]
        hints = ["Đối chiếu từng khoảng từ âm chủ. Giữ ba nốt còn lại.","Bốn khoảng cách từ âm chủ là 0, 2, 4, 7 bán âm."]
    if s == 0:
        hints[0] = {
            "ear": "Gõ phách 3 của ô đầu cùng A. Trong B tiếng vỗ đến sau tiếng trầm một bước. Chọn ô 1, phách 3 rồi nghe lại trước khi kiểm.",
            "grid": "Bấm bước 1 hai lần để giữ hai bước. Để bước 2 trống. Bấm bước 4 một lần rồi bước 11 hai lần. Nghe lại chỗ nghỉ giữa hai cụm.",
            "interval": "Đô–Rê–Mi có ba tên. Đi lên bốn lần từ MIDI 60, dừng tại Mi 64. Chọn lên, 4 và Mi. Thử lại từ gốc khác trong đề mới.",
            "scale": "Thử 2 2 1 2 2 2 1. Hát thầm từ Mi tới Fa và Si tới Đô. Đổi chỗ hai bước đầu tiên khác nhau rồi nghe lại cả vòng.",
            "chord": "Chọn gốc Rê. Để Fa 65 dưới La 69 và Rê 74. Khối tiếp theo thử Fa 65, La 69, Đô 72. Hai phím đứng yên dù gốc đổi.",
            "repair": "Từ Đô lên bậc hai cần hai bán âm. Tiếng thứ hai đang cao hơn dự định. Chọn vị trí 2, đặt Rê 62 rồi nghe B.",
        }[k]
    return DrillPrompt(lesson=LESSON[k],task=goal,hints=hints,sounds=sounds,anchor=root,spellings=SPELLINGS)


def spelling(root: int, delta: int) -> str:
    names = ["Đô","Rê","Mi","Fa","Sol","La","Si"]
    degree = {4:2,3:2,-3:-2,7:4,-5:-3,5:3}[delta]
    idx = (DEGREES.index(root%12)+degree)%7
    return names[idx]+{0:"",1:"♯",11:"♭"}[(root+delta-DEGREES[idx])%12]


SPELLINGS = "Đô Đô♯ Rê♭ Rê Rê♯ Mi♭ Mi Fa Fa♯ Sol♭ Sol Sol♯ La♭ La La♯ Si♭ Si Đô♭ Mi♯ Fa♭ Si♯".split()


def grade_chord(seed: int, values: list[int], other: list[int]) -> tuple[str,str]:
    tonic = TONICS[seed%7]
    root = (tonic+2)%12
    if len(values)<4 or not all(48<=n<=84 for n in values[1:]+other):
        return "missing","Chọn gốc và các phím cho hợp âm đầu."
    declared,*notes = values
    classes = {n%12 for n in notes}
    if classes=={root,(tonic+6)%12,(tonic+9)%12}:
        return "third",f"{name(tonic+6)} cao hơn {name(tonic+5)} một bán âm. Hạ nốt ba và nghe lại."
    if classes!={(tonic+i)%12 for i in [2,5,9]}:
        return "component","Kiểm bậc 2, 4 và 6. Đảo bè vẫn phải giữ đủ ba tên."
    if declared!=root:
        return "root","Gốc là bậc hai, có thể nằm trên bass."
    if seed%3!=1 and min(notes)%12!=(tonic+(5 if seed%3==0 else 9))%12:
        return "bass","Đủ thành phần. Chuyển nốt ba xuống đáy khi đảo một, nốt năm khi đảo hai."
    candidates = [{(tonic+DEGREES[(i+j)%7])%12 for j in [0,2,4]} for i in range(7) if i!=1]
    if {n%12 for n in other} not in candidates:
        return "next","Hợp âm đầu đúng. Chọn bậc khác trong giọng rồi lấy cách bậc."
    if not set(notes).intersection(other):
        return "hold","Chưa giữ cùng phím. Dời một nốt chung về cùng quãng tám."
    return "ok","Hai khối trong giọng có phím chung. Nghe riêng đường bass trước khi chọn cách nối."


def check(a: DrillAnswer) -> tuple[str,str]:
    k,s,v=a.skill,a.seed,a.values
    if a.listening!="heard":
        return "unheard","Chưa kiểm phần nghe. Giữ nháp và thử lại khi nghe rõ."
    if k=="ear":
        pos,shift=target(s)
        if len(v)!=2 or v[0]!=pos//4+1:
            return "bar","Ô chưa khớp. Đếm bốn phách mỗi ô theo tiếng trầm mạnh."
        if v[1]!=pos%4+1:
            return "beat","Đúng ô, lệch phách. Gõ theo A trong lúc nghe B."
        return "ok","Đúng vị trí. Tiếng vỗ "+("sớm" if shift<0 else "trễ")+" một móc kép."
    if k=="grid":
        if len(v)!=16:
            return "missing","Cần đủ lưới một ô."
        for i,(x,y) in enumerate(zip(v,grid(s)),1):
            if bool(x)!=bool(y):
                return "position",f"Bước {i} cần "+("vào nốt." if y else "để trống.")
            if x!=y:
                return "duration",f"Bước {i} đúng đầu, cần dài {y} bước."
    if k=="interval":
        root,delta,_,_=interval(s)
        if len(v)!=4:
            return "missing","Chọn đủ bốn dữ kiện."
        if v[1]!=(1 if delta>0 else -1):
            return "direction","Kiểm hướng lên hoặc xuống so với gốc."
        if v[2]!=abs(delta):
            return "distance","Đếm lần đổi phím, bỏ phím xuất phát."
        if v[0]!=root+delta:
            return "pitch","Độ rộng khai đúng. Tìm lại phím từ đúng quãng tám."
        if not 0<=v[3]<len(SPELLINGS) or SPELLINGS[v[3]]!=spelling(root,delta):
            return "spelling","Đúng cao độ. Kiểm tên chữ cái của nốt đích theo số quãng, kể cả tên đồng âm."
    if k=="scale":
        if len(v)!=7:
            return "missing","Cần đủ bảy bước."
        for i,(x,y) in enumerate(zip(v,MINOR if s%2 else MAJOR),1):
            if x!=y:
                return "step",f"Sai đầu tiên từ bậc {i} tới {i+1}. Thử {y} bán âm, rồi kiểm lại phần sau."
    if k=="chord":
        return grade_chord(s,v,a.other)
    if k=="repair":
        original,pos=repair(s)
        if len(v)!=2 or v[0]!=pos+1:
            return "locate","Tìm lại vị trí lệch bằng cách đếm từ âm chủ."
        if v[1]!=original[pos]:
            return "replacement","Đúng chỗ. Chỉ hạ phím đó một bán âm."
    return "ok","Khớp yêu cầu kỹ thuật. Nghe lại và tự chọn cách dùng trong bài của bạn."


@router.post("/check")
def grade(item: DrillAnswer) -> DrillFeedback:
    code,detail=check(item)
    return DrillFeedback(code=code,detail=detail)
