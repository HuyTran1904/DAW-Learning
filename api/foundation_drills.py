"""Deterministic tasks. Only a learner's explicit response can earn technical credit."""
from typing import Literal
from fastapi import APIRouter
from pydantic import Field
from .classroom import Model
from .foundation import ListeningExample, line, note, SCALES, stack, pulse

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
    after: list[ListeningExample] = []
    key_names: list[str] = []
    version: int = 2
    choices: list[str] = []
    keyboard_scale: bool = False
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
    if 2000 <= seed < 3000:
        x=(seed-2000)%64
        pattern[x%4],pattern[6+x//4%4],pattern[12+x//16] = 1,2,1
        return pattern
    if 1000 <= seed < 2000:
        x = (seed-1000) % 128
        pattern[1+x%2] = 1 + x//2%2
        pattern[5+x//4%4] = 1
        pattern[10+x//16%4] = 1+x//64
        return pattern
    pattern[0],pattern[3+seed%5],pattern[10+seed%4] = 2,1,2
    return pattern


def interval(seed: int) -> tuple[int,int,int,str]:
    if 2000<=seed<3000:
        root, delta, number, quality, _ = INTERVALS[(seed-2000)%len(INTERVALS)]
        return root, delta, number, quality
    # natural letter origins, explicit diatonic spelling of the target
    root = [60,62,65,67,69,64][seed%6]
    delta = [4,4,-3,7,-5,3,5][seed%7]
    return root,delta,{4:1,-3:2,7:3,-5:4,3:2,5:4}[delta],{
        4:"ba trưởng",-3:"ba thứ",7:"năm đúng",-5:"bốn đúng",3:"ba thứ",5:"bốn đúng"}[delta]


def repair(seed: int) -> tuple[list[int],int]:
    root = TONICS[seed%7]
    if 2000<=seed<3000:
        return [root+i for i in [0,3,5,7]], 1+seed%3
    return [root+i for i in [0,2,4,7]],1+seed%3


def target(seed: int) -> tuple[int,int]:
    return (seed*5+2)%16, (-1 if seed%2 else 1)


def rests(seed: int) -> tuple[int, ...]:
    if 2000<=seed<3000:
        pos,_ = target(seed)
        return ((pos+3)%16,(pos+7+(seed-2000)//16%6)%16)
    if 1000 <= seed < 2000:
        pos, _ = target(seed)
        return ((pos + 2 + ((seed-1000)//16)%12) % 16,)
    return ()


def rhythm(position: int, shift: int, label: str, gaps: tuple[int, ...]=()) -> ListeningExample:
    notes = [note(36,i,track="Kick",velocity=75 if i%4==0 else 50) for i in range(16)]
    notes += [note(39,i+(shift/4 if i==position else 0),track="Clap") for i in range(16) if i not in gaps]
    return ListeningExample(label=label,notes=notes,beats=16,bpm=106)


@router.post("/task")
def task(item: DrillSpec) -> DrillPrompt:
    s,k = item.seed,item.skill
    if k=="ear" and 4000<=s<4140:
        return listening(s)[0]
    if 3000<=s<4000:
        return recognize(k,s)[0]
    root = TONICS[s%7]
    advanced=2000<=s<3000
    sounds = []
    if k=="ear":
        pos, shift = target(s)
        sounds = [rhythm(pos,0,"A",rests(s)),rhythm(pos,shift,"B",rests(s))]
        goal = "B có một tiếng vỗ rời khỏi trống. Chọn ô và phách gốc của nó trong A. Mỗi ô có bốn phách."
        hints = ["Đếm từ tiếng trầm mạnh. Tìm chỗ tiếng vỗ tách đôi với tiếng trầm.",f"Nghe lại ô {pos//4+1}. Gõ bốn phách theo A."]
    elif k=="grid":
        pattern = grid(s)
        goal = "Đặt ba nốt trên 16 bước. Mỗi lần bấm đổi nghỉ → 1 → 2 → nghỉ. Số là độ dài tính bằng bước."
        hints = ["Mỗi cụm bốn bước là một phách. Chừa trống phần đuôi.", "Vị trí và độ dài · "+", ".join(f"{i+1} dài {n}" for i,n in enumerate(pattern) if n)]
        sounds = [ListeningExample(label="Mẫu",beats=4,bpm=(84+4*(s%6) if advanced else 74),notes=[note(60,i/4,n/4) for i,n in enumerate(pattern) if n])]
        if not s:
            goal += " " + hints[1]
    elif k=="interval":
        root,delta,_,quality = interval(s)
        direction="lên" if delta>0 else "xuống" if delta<0 else "cùng cao độ"
        goal = f"Từ {name(root)} (MIDI {root}), tìm nốt {direction} một quãng {quality}. Chọn phím, hướng, độ rộng và tên nốt đích."
        sounds = [line("Gốc",[root])]
        hints = ["Đếm tên cả nốt đầu và đích, rồi đếm số lần sang phím kề nhau.",f"Đi {abs(delta)} bán âm. Tên chữ cái phải đúng dù phím đen có hai tên."]
    elif k=="scale":
        minor = s%2==1
        goal = f"Từ {name(root)}, dựng {'thứ tự nhiên' if minor else 'trưởng'} bằng 7 bước. Mỗi bước ghi số bán âm."
        hints = ["Hai lần sang phím kề nhau là một cung.", "Thử đếm "+" ".join(map(str,MINOR if minor else MAJOR))]
        sounds = [line("Âm chủ",[root])]
        if advanced:
            goal=f"Từ {name(root)} MIDI {root}, chọn tám phím đi lên trong âm giai {'thứ tự nhiên' if minor else 'trưởng'}, gồm cả hai đầu. Nghe lại bước hẹp."
    elif k=="chord":
        inv = s%3
        goal = f"Dựng bậc ii trong {name(root)} trưởng. "+["Đảo một, nốt ba ở đáy.","Tự chọn cách xếp.","Đảo hai, nốt năm ở đáy."][inv]
        goal += " Chọn gốc. Sau đó dựng hợp âm khác trong giọng, giữ ít nhất một phím chung ở đúng cao độ."
        sounds = [line("Âm chủ",[root])]
        hints = ["Đếm từ bậc hai, lấy cách bậc hai lần. Bass là tiếng thấp nhất.",f"Gốc {name(root+2)}. Lên ba rồi bốn bán âm. Thử nối với bậc IV."]
        if advanced:
            mode,degree,bass,exact = chord_goal(s)
            roman = (["I","ii","iii","IV","V","vi","vii°"],["i","ii°","III","iv","v","VI","VII"],["i","ii°","III+","iv","V","VI","vii°"])[mode][degree]
            relation="cùng phím" if exact else "cùng tên, được đổi quãng tám"
            goal=f"{name(root)} {list(SCALES)[mode].lower()} · dựng {roman}, chọn gốc. "+["Xếp tùy ý.","Đảo một.","Đảo hai."][bass]+f" Nối một bậc khác với nốt chung {relation}."
            hints=["Lấy bậc đã cho rồi đếm cách bậc hai lần. Kiểm riêng nốt dưới cùng.", "Các bước từ chủ âm (bán âm) · "+" ".join(map(str,list(SCALES.values())[mode]))]
    else:
        original,wrong = repair(s)
        error = original.copy()
        error[wrong]+=1
        goal = f"Đề yêu cầu bậc 1–2–3–5 trong {name(root)} trưởng. Một nốt cao hơn một bán âm. Khoanh vị trí, thay nốt đó và nghe lại."
        sounds = [line("A · tìm lỗi",error)]
        hints = ["Đối chiếu từng khoảng từ âm chủ. Giữ ba nốt còn lại.","Bốn khoảng cách từ âm chủ là 0, 2, 4, 7 bán âm."]
        if advanced:
            goal=f"Sửa mẫu bậc 1–3–4–5 của {name(root)} thứ tự nhiên. Một nốt cao hơn yêu cầu một bán âm. Nghe A, thay nốt rồi nghe B."
            hints[1]="Bốn khoảng cách từ âm chủ là 0, 3, 5, 7 bán âm."
    if s == 0:
        hints[0] = {
            "ear": "Gõ phách 3 của ô đầu cùng A. Trong B tiếng vỗ đến sau tiếng trầm một bước. Chọn ô 1, phách 3 rồi nghe lại trước khi kiểm.",
            "grid": "Bấm bước 1 hai lần để giữ hai bước. Để bước 2 trống. Bấm bước 4 một lần rồi bước 11 hai lần. Nghe lại chỗ nghỉ giữa hai cụm.",
            "interval": "Đô–Rê–Mi có ba tên. Đi lên bốn lần từ MIDI 60, dừng tại Mi 64. Chọn lên, 4 và Mi. Thử lại từ gốc khác trong đề mới.",
            "scale": "Thử 2 2 1 2 2 2 1. Hát thầm từ Mi tới Fa và Si tới Đô. Đổi chỗ hai bước đầu tiên khác nhau rồi nghe lại cả vòng.",
            "chord": "Chọn gốc Rê. Để Fa 65 dưới La 69 và Rê 74. Khối tiếp theo thử Fa 65, La 69, Đô 72. Hai phím đứng yên dù gốc đổi.",
            "repair": "Từ Đô lên bậc hai cần hai bán âm. Tiếng thứ hai đang cao hơn dự định. Chọn vị trí 2, đặt Rê 62 rồi nghe B.",
        }[k]
    labels = []
    if k=="scale" or k=="chord":
        mode = (s%2 if k=="scale" else chord_goal(s)[0] if advanced else 0)
        labels=key_names(root,mode)
    return DrillPrompt(lesson=LESSON[k],task=goal,hints=hints,sounds=sounds,anchor=root,spellings=SPELLINGS, keyboard_scale=advanced and k=="scale",key_names=labels)


def key_names(root: int, mode: int) -> list[str]:
    natural="Đô Rê Mi Fa Sol La Si".split()
    first=natural.index(name(root).rstrip("♭♯"))
    labels=NAMES.copy()
    for i,offset in enumerate(list(SCALES.values())[mode]):
        j=(first+i)%7
        pitch=(root+offset)%12
        labels[pitch]=natural[j]+{0:"",1:"♯",11:"♭"}[(pitch-DEGREES[j])%12]
    return labels


def spelling(root: int, delta: int) -> str:
    names = ["Đô","Rê","Mi","Fa","Sol","La","Si"]
    degree = {4:2,3:2,-3:-2,7:4,-5:-3,5:3}[delta]
    idx = (DEGREES.index(root%12)+degree)%7
    return names[idx]+{0:"",1:"♯",11:"♭"}[(root+delta-DEGREES[idx])%12]


SPELLINGS = "Đô Đô♯ Rê♭ Rê Rê♯ Mi♭ Mi Fa Fa♯ Sol♭ Sol Sol♯ La♭ La La♯ Si♭ Si Đô♭ Mi♯ Fa♭ Si♯".split()


def grade_chord(seed: int, values: list[int], other: list[int]) -> tuple[str,str]:
    if 2000<=seed<3000:
        return grade_connection(seed,values,other)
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
    if 3000<=s<4000 or (k=="ear" and 4000<=s<4140):
        prompt, answer = listening(s) if s>=4000 else recognize(k,s)
        return ("ok" if v==[answer] else "choice"),("Đúng. " if v==[answer] else "Thử lại. ")+prompt.hints[1]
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
        expected=grid(s)
        if any(v) and [i%4 for i,x in enumerate(v) if x]==[i%4 for i,y in enumerate(expected) if y] and [bool(x) for x in v]!=[bool(x) for x in expected]:
            return "group","Đúng vị trí trong phách nhưng nhầm nhóm bốn bước. Đếm lại phách trước khi dời nốt."
        for i,(x,y) in enumerate(zip(v,expected),1):
            if bool(x)!=bool(y):
                return "position",f"Bước {i} cần "+("vào nốt." if y else "để trống.")
            if x!=y:
                return "duration",f"Bước {i} đúng đầu, cần dài {y} bước."
    if k=="interval":
        root,delta,_,_=interval(s)
        if len(v)!=4:
            return "missing","Chọn đủ bốn dữ kiện."
        if v[1]!=(1 if delta>0 else -1 if delta<0 else 0):
            return "direction","Kiểm hướng lên hoặc xuống so với gốc."
        if v[2]!=abs(delta):
            return "distance","Đếm lần đổi phím, bỏ phím xuất phát."
        if v[0]!=root+delta:
            return "pitch","Độ rộng khai đúng. Tìm lại phím từ đúng quãng tám."
        if v[3]==-9:
            return "notation","Đúng phím MIDI. Chưa xác định tên nốt. Đếm cả tên gốc và đích."
        if not 0<=v[3]<len(SPELLINGS) or SPELLINGS[v[3]]!=written(s):
            return "spelling","Đúng cao độ. Kiểm tên chữ cái của nốt đích theo số quãng, kể cả tên đồng âm."
    if k=="scale":
        if 2000<=s<3000:
            if len(v)!=8 or v[0]!=TONICS[s%7]:
                return "anchor","Cần tám phím, bắt đầu đúng nốt và quãng tám đã cho."
            v=[y-x for x,y in zip(v,v[1:])]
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
    if item.listening=="heard" and not 3000<=item.seed<4140:
        detail += " "+solution(item)
    return DrillFeedback(code=code,detail=detail)

def intervals() -> list[tuple[int,int,int,str,str]]:
    result=[]
    names="Đô Rê Mi Fa Sol La Si".split()
    types=[(1,0,"một đúng"),(2,1,"hai thứ"),(2,2,"hai trưởng"),(3,3,"ba thứ"),
           (3,4,"ba trưởng"),(4,5,"bốn đúng"),(4,6,"bốn tăng"),(5,6,"năm giảm"),
           (5,7,"năm đúng"),(6,8,"sáu thứ"),(6,9,"sáu trưởng"),(7,10,"bảy thứ"),
           (7,11,"bảy trưởng"),(8,12,"tám đúng")]
    for number,width,quality in types:
        for i,base in enumerate(DEGREES):
            for sign in ([1,-1] if width else [1]):
                j=(i+sign*(number-1))%7
                delta=width*sign
                mark={0:"",1:"♯",11:"♭"}.get((base+delta-DEGREES[j])%12)
                if mark is not None and names[j]+mark in SPELLINGS:
                    result.append((60+base,delta,number,quality,names[j]+mark))
    return result


INTERVALS=intervals()


def written(s:int) -> str:
    if 2000<=s<3000:
        return INTERVALS[(s-2000)%len(INTERVALS)][4]
    return spelling(*interval(s)[:2])


def chord_goal(s:int) -> tuple[int,int,int,bool]:
    x=s-2000
    group=x//7%15
    return (group//7,group%7 if group<14 else 4,x//105%3,bool(x//315%2))


def grade_connection(s:int,values:list[int],other:list[int]) -> tuple[str,str]:
    mode,degree,bass,exact=chord_goal(s)
    scale=[(TONICS[s%7]+n)%12 for n in list(SCALES.values())[mode]]
    triads=[[scale[(i+j)%7] for j in (0,2,4)] for i in range(7)]
    triad=triads[degree]
    if len(values)<4 or not all(48<=n<=83 for n in values[1:]+other):
        return "missing","Chọn đủ gốc và nốt trong phạm vi phím."
    if {n%12 for n in values[1:]}!=set(triad):
        return "component","Kiểm các bậc cách nhau. Với V trong thứ hòa âm hãy nâng bậc bảy."
    if values[0]!=triad[0]:
        return "root","Đặt lại tên gốc theo bậc được hỏi."
    if bass and min(values[1:])%12!=triad[bass]:
        return "bass","Đủ nốt. Kiểm nốt thấp nhất theo thế đảo."
    if {n%12 for n in other} not in [set(c) for c in triads if c!=triad]:
        return "next","Dựng thêm hợp âm ba khác theo cùng thang âm."
    mod=128 if exact else 12
    if not {n%mod for n in values[1:]}.intersection(n%mod for n in other):
        return "hold","Chưa có nốt chung "+("ở cùng cao độ." if exact else "theo tên.")
    return "ok","Đúng thành phần và cách nối. Tự nghe bass trước khi chọn."


def recognize(k:Skill,s:int) -> tuple[DrillPrompt,int]:
    n=s-3000
    root=TONICS[n%7]
    b=n//7%2
    example=line("A",[root,root+(-3 if b else 3)])
    question="Nốt thứ hai đi đâu?"
    options=["Cao hơn","Thấp hơn"]
    why="Khoảng cách ba bán âm. Đích "+("nằm dưới" if b else "nằm trên")+" gốc."
    if k=="chord":
        example=stack("A",[root,root+4-b,root+7])
        question,options="Khối vừa nghe thuộc loại nào?",["Trưởng","Thứ"]
        why=f"Giữ gốc và năm. Nốt ba cách gốc {4-b} bán âm."
    elif k=="scale":
        example=line("A",[root+p for p in list(SCALES.values())[b]]+[root+12])
        question,options="Âm giai nào vừa đi lên?",["Trưởng","Thứ tự nhiên"]
        why="So vị trí nửa cung đầu tiên ở "+("bậc 2–3." if b else "bậc 3–4.")
    elif k=="repair":
        example=line("A",[root,root+2,root+4+b,root+7])
        question,options="Trong mẫu 1–2–3–5 trưởng, nốt thứ ba thế nào?",["Đúng","Cao một bán âm"]
        why=f"Nốt ba cách gốc {4+b} bán âm. Đề yêu cầu bốn."
    elif k in ("grid","ear"):
        b=n%2
        if k=="grid":
            example=ListeningExample(label="A",beats=4,notes=[note(60,i,.25) for i in range(4) if i!=1+b])
            question,options="Phách nào nghỉ?",["Hai","Ba"]
            why=f"Đếm cả chỗ im ở phách {2+b}."
        else:
            pos=1+n//2%14
            example=rhythm(pos,1 if b else -1,"A")
            question,options="Cú vỗ tách khỏi trống theo hướng nào?",["Sớm","Trễ"]
            why=f"Ô {pos//4+1} phách {pos%4+1}. Tiếng vỗ "+("sau" if b else "trước")+" trống một bước."
    return DrillPrompt(task=question,lesson=LESSON[k],anchor=root,sounds=[example],choices=options,
        hints=["Nghe lại từ đầu, giữ mốc đầu tiên.",why],spellings=[]),b


def solution(a:DrillAnswer) -> str:
    s=a.seed
    if a.skill=="interval":
        r,d,_,q=interval(s)
        return f"Quãng {q} · {written(s)} ở phím {r+d}."
    if a.skill=="scale":
        return "Các bước · "+" ".join(map(str,MINOR if s%2 else MAJOR))
    if a.skill=="repair":
        ns,i=repair(s)
        return f"Nốt {i+1} về MIDI {ns[i]}. Các nốt khác giữ nguyên."
    if a.skill=="grid":
        return "Lưới · "+", ".join(f"{i+1} dài {n}" for i,n in enumerate(grid(s)) if n)
    if a.skill=="ear":
        pos,_=target(s)
        return f"Mốc ô {pos//4+1}, phách {pos%4+1}."
    mode,degree,_,_=chord_goal(s) if 2000<=s<3000 else (0,1,0,True)
    names=key_names(TONICS[s%7],mode)
    return "Ba phím theo gốc · "+" ".join(names[(TONICS[s%7]+list(SCALES.values())[mode][(degree+i)%7])%12] for i in (0,2,4))


COUNTS=dict(ear=96,grid=64,interval=len(INTERVALS),scale=14,chord=630,repair=21)
BASIC=dict(ear=28,grid=2,interval=14,scale=14,chord=14,repair=14)

def listening(s: int) -> tuple[DrillPrompt,int]:
    # Alternating, reproducible order. The audio transport sees neutral labels.
    x=(s-4000)%140
    section,j=divmod(x,14)
    root=TONICS[j//2]
    answer=(j+j//2+section)%2
    extras=[]
    question="B đi hướng nào so với A?"
    choices=["Lên","Xuống"]
    sounds=[line("A",[root]),line("B",[root+(4 if not answer else -4)])]
    reason="So đích với cùng một gốc. Đích "+("thấp hơn." if answer else "cao hơn.")
    if section==1:
        question="Nốt cuối tiếp tục đi lên hay đổi hướng?"
        choices=["Đi tiếp","Đổi hướng"]
        sounds=[line("A",[root,root+3,root+(1 if answer else 5)])]
        reason="Hát hai bước cuối. Khoảng cuối "+("đi xuống." if answer else "đi lên.")
    if section==2:
        question="Quãng nào rộng hơn?"
        choices=["A","B"]
        sounds=[line(l,[root,root+3+(i==answer)]) for i,l in enumerate("AB")]
        reason="Từ cùng gốc, "+choices[answer]+" đi bốn bán âm. Quãng kia đi ba."
    if section in (3,4):
        question="Hợp âm nào là thứ?"
        choices=["A","B"]
        sounds=[]
        for i,l in enumerate("AB"):
            third=root+4-int(i==answer)
            pitches=[root,third,root+7] if section==3 else [third,root+7,root+12]
            sounds.append(stack(l,pitches))
            extras.append(line("Nốt ba "+l,[root,third]))
        reason=choices[answer]+" có nốt ba cách gốc ba bán âm. "+("Ở thế đảo một, nó nằm dưới cùng." if section==4 else "Nghe riêng gốc với nốt ba.")
    if section==5:
        question="Tiếng vỗ nào rời khỏi trống?"
        choices=["Phách 2","Phách 3"]
        sounds=[pulse("A",[0,1,2,3]),pulse("B",[i+(.25 if i==1+answer else 0) for i in range(4)])]
        reason="Gõ bốn tiếng trầm. Vỗ tách khỏi trống ở "+choices[answer].lower()+"."
    if section==6:
        question="Chỗ nghỉ rơi vào đâu?"
        choices=["Phách 2","Phách 3"]
        sounds=[ListeningExample(label="A",beats=4,notes=[note(root,i) for i in range(4) if i!=1+answer])]
        reason="Đếm cả bốn phách, kể cả khoảng trống tại "+choices[answer].lower()+"."
    if section==7:
        question="Sáu cú đều được nhấn theo cách nào?"
        choices=["Ba nhóm đôi","Hai nhóm ba"]
        sounds=[line("A",[root]*6,2+answer)]
        reason="Đếm từ cú mạnh đầu. Nhấn lại sau "+str(2+answer)+" tiếng."
    if section==8:
        question="Bass ở khối thứ hai đi đâu?"
        choices=["Lên","Xuống"]
        bass=[note(root-12,0,1.8,54,"Bass"),note(root-12+(-5 if answer else 5),2,1.8,54,"Bass")]
        block=stack("A",[root+4,root+7],[root+4,root+7])
        block.notes.extend(bass)
        sounds=[block]
        extras=[ListeningExample(label="Bass riêng",beats=4,notes=bass)]
        reason="Giữ nguyên bè trên. Bass đi "+("xuống" if answer else "lên")+" năm bán âm. Tách bass rồi ghép lại."
    if section==9:
        question="Điều gì thay đổi giữa hai câu?"
        choices=["Cao độ cuối","Lúc vào nốt cuối"]
        a=line("A",[root,root+2,root+4,root+2])
        b=a.model_copy(deep=True)
        b.label="B"
        for item in (a,b):
            item.notes[-1].length=100
        if answer:
            b.notes[-1].tick+=120
        else:
            b.notes[-1].pitch+=2
        sounds=[a,b]
        reason=choices[answer]+" thay đổi. Nghe lại hai nốt cuối rồi tự chọn bản muốn giữ."
    return DrillPrompt(lesson=["F02.04","F03.06","F02.04","F03.01","F03.02","F01.06","F01.04","F01.03","F03.04","F03.06"][section],
        task=question,choices=choices,sounds=sounds,after=extras,anchor=root,spellings=[],
        hints=["Dùng cùng mức nghe, gõ mốc rồi nghe lại.",reason]),answer
