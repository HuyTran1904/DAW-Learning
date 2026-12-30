"""One score per mix. MIDI and the audio renderer consume exactly these events."""
from __future__ import annotations
from itertools import product
from io import BytesIO
import numpy as np
from scipy.io import wavfile

from .practice_score import Note,Score,progression_pair,RATE

LESSONS={
    "R&B":(
        "Xếp bè · Trong Piano roll, giữ bass. Từ ô 1 tới ô {end}, đưa từng nốt trên về vị trí hợp âm gần nhất. Nghe xem bè trên có bớt nhảy không.",
        "Nốt màu · Trong Piano roll, thêm nốt bậc bảy theo giọng ở phách 1 ô {end}. Nghe độ căng trước khi quay lại đầu.",
        "Rải hợp âm · Trong Piano roll, dời hai nốt trên lần lượt 1/16 và 1/8 phách (30 và 60 tick ở PPQ 480) ở phách 1 mỗi ô. Nghe độ tách của ba tiếng."),
    "Trap":(
        "Cụm hi-hat · Trong Piano roll, chia đôi mỗi móc đơn ở phách 4 ô {end}. Nghe hai tiếng hi-hat mới trước khi trở về đầu.",
        "Nhấn hi-hat · Trong Piano roll, hạ velocity hi-hat ở nửa sau từng phách. Nghe xem nhịp có rõ hơn khi kick vào không.",
        "Khoảng trống · Trong Piano roll, bỏ hai hi-hat ở phách 3 ô {end}. Nghe phần bass lộ ra trước phách 4."),
    "Pop":(
        "Điểm vào hook · Trong Piano roll, thay nốt ngân ở ô {end} bằng bốn hợp âm ngắn trên phách 1, 2, 3, 4. Đếm khoảng nghỉ giữa các tiếng.",
        "Đón phách · Trong Piano roll, đưa lần đánh thứ hai ở ô {end} từ phách 3 về nửa cuối phách 2. Nghe độ đẩy trước hook.",
        "Chừa chỗ cho lời · Trong Piano roll, cắt đuôi phần đệm trước phách 4 ô {end}. Nghe khoảng trống khi clap còn vang."),
}


def family(style:str)->str:
    if style=="Trap":
        return "Trap"
    if style in ("R&B","Pop R&B","Neo-Soul"):
        return "R&B"
    if style in ("Modern Pop","Pop Ballad"):
        return "Pop"
    raise ValueError("choose a supported style")


def lesson(style:str,focus:int,bars:int)->str:
    return LESSONS[family(style)][focus-1].format(end=min(4,bars))


def closest(voices:tuple[int,...],previous:tuple[int,...])->tuple[int,...]:
    # Preserve each pitch class, allow inversions. Minimize absolute voice travel.
    options=[range(48+p%12,78,12) for p in voices]
    candidates={tuple(sorted(c)) for c in product(*options)}
    def cost(chord:tuple[int,...])->tuple:
        return sum(abs(a-b) for a,b in zip(chord,previous,strict=True)),chord
    return min(candidates,key=cost)


def pair(style:str,focus:int,root:str,major:bool,bpm:int,bars:int,solo:bool)->tuple[Score,Score]:
    group=family(style)
    if focus not in (1,2,3):
        raise ValueError("unknown lesson")
    base=progression_pair(root,bars,False,bpm,major)[0]
    target=min(4,bars)-1
    def score(changed:bool)->Score:
        events=[]
        previous=()
        for bar in range(bars):
            start=bar*1920
            voices=tuple(n.pitch for n in base.notes[3*bar:3*bar+3])
            bass=voices[0]-12
            if not solo:
                events.append(Note(start,1650,bass,69,1))
                for offset in (0,960):
                    events.extend([Note(start+offset,180,36,91,9),Note(start+offset+480,100,39,65,9)])
            if not solo or group=="Trap":
                for offset in range(0,1920,240):
                    if changed and group=="Trap" and focus==3 and bar==target and 960<=offset<1440:
                        continue
                    velocity=36 if changed and group=="Trap" and focus==2 and offset%480 else 64
                    events.append(Note(start+offset,80,42,velocity,9))
                    if changed and group=="Trap" and focus==1 and bar==target and offset>=1440:
                        events.append(Note(start+offset+120,80,42,64,9))
            if solo and group=="Trap":
                continue
            pattern=[(0,1800)]
            if group=="R&B" and changed:
                if focus==1 and previous:
                    voices=closest(voices,previous)
                if focus==2 and bar==target:
                    intervals=(11,10,10,11) if major else (10,11,11,10)
                    voices+= (voices[0]+intervals[bar%4],)
            if group=="Pop" and bar==target:
                if focus==1 and changed:
                    pattern=[(x,320) for x in range(0,1920,480)]
                elif focus==2:
                    pattern=[(0,600),(720 if changed else 960,600)]
                elif focus==3 and changed:
                    pattern=[(0,1440)]
            for offset,length in pattern:
                for i,pitch in enumerate(voices):
                    delay=30*i if changed and group=="R&B" and focus==3 else 0
                    events.append(Note(start+offset+delay,length-delay,pitch,72,0))
            previous=voices
        labels=list(base.labels)
        if solo and group=="Trap":
            labels=[f"Ô {i+1}" for i in range(bars)]
        if changed and group=="R&B" and focus==2:
            labels[target]+="maj7" if intervals[target]==11 else "7"
        return Score(bpm,bars,tuple(sorted(events,key=lambda n:(n.tick,n.channel,n.pitch))),tuple(labels))
    return score(False),score(True)


def validate_pair(a:Score,b:Score,style:str,focus:int)->bool:
    if (a.bars,a.bpm)!=(b.bars,b.bpm) or a.notes==b.notes:
        return False
    group=family(style)
    if group=="R&B" and focus==2:
        i=min(4,a.bars)-1
        before=[n for n in a.notes if n.channel==0 and n.tick==i*1920]
        added=set(b.notes)-set(a.notes)
        if len(before)!=3 or len(added)!=1 or set(a.notes)-set(b.notes):
            return False
        note=next(iter(added))
        semis=note.pitch-before[0].pitch
        if semis not in (10,11) or note!=Note(i*1920,1800,note.pitch,72,0):
            return False
        expected=list(a.labels)
        expected[i]+="maj7" if semis==11 else "7"
        return tuple(expected)==b.labels
    if a.labels!=b.labels:
        return False
    def layer(n:Note)->bool:
        return n.channel==9 and n.pitch==42 if group=="Trap" else n.channel==0
    if [n for n in a.notes if not layer(n)]!=[n for n in b.notes if not layer(n)]:
        return False
    if group=="Trap" and focus==2:
        return any(x.velocity!=y.velocity for x,y in zip(a.notes,b.notes))
    def notation(s:Score)->list:
        return [(n.tick,n.pitch,n.length) for n in s.notes if layer(n)]
    return notation(a)!=notation(b)


def weighted(x:np.ndarray)->float:
    from scipy.signal import lfilter
    """K-weighted RMS proxy on the synthesized mono preview, without loudness gating."""
    k=np.tan(np.pi*1681.974450955533/RATE)
    q=.7071752369554196
    vh=10**(3.999843853973347/20)
    vb=vh**.4996667741545416
    y=lfilter([vh+vb*k/q+k*k,2*(k*k-vh),vh-vb*k/q+k*k],
              [1+k/q+k*k,2*(k*k-1),1-k/q+k*k],x)
    k=np.tan(np.pi*38.13547087602444/RATE)
    q=.5003270373238773
    z=lfilter([1,-2,1],[1,2*(k*k-1)/(1+k/q+k*k),(1-k/q+k*k)/(1+k/q+k*k)],y)
    return float(np.sqrt(np.mean(z*z)))


def encode(a:Score,b:Score)->tuple[bytes,bytes]:
    x,y=a.render(),b.render()
    levels=weighted(x),weighted(y)
    if min(levels)<=0:
        raise ValueError("silent layer")
    target=min(.08,.89*levels[0]/np.max(abs(x)),.89*levels[1]/np.max(abs(y)))
    def wave(signal:np.ndarray,level:float)->bytes:
        out=BytesIO()
        wavfile.write(out,RATE,(signal*target/level).astype("<f4"))
        return out.getvalue()
    return wave(x,levels[0]),wave(y,levels[1])

def listening(a:Score,b:Score,style:str,focus:int)->tuple[str,str]:
    """Derive the listening region and reveal from the same reference events."""
    group=family(style)
    changed=set(a.notes)^set(b.notes)
    region=sorted({n.tick//1920+1 for n in changed})
    if not region:
        raise ValueError("unchanged")
    where="ô "+", ".join(map(str,region))
    questions={
        "R&B":["Bè cao chuyển quãng xa hơn ở bản nào?","Bạn có nghe thêm một nốt trên cùng không?","Ba nốt vào cùng lúc hay nối tiếp?"],
        "Trap":["Có bao nhiêu tiếng hi-hat ở phách 4?","Tiếng ở nửa sau mỗi phách mạnh hay nhẹ hơn?","Có tiếng hi-hat ở phách 3 không?"],
        "Pop":["Bạn đếm được mấy lần hợp âm vào?","Lần đánh thứ hai đến trước hay đúng phách 3?","Phần đệm còn vang ở phách 4 không?"]
    }
    question=f"Lặp {where}. "+questions[group][focus-1]
    if group=="R&B" and focus==2:
        extra,=set(b.notes)-set(a.notes)
        names="C D♭ D E♭ E F G♭ G A♭ A B♭ B".split()
        i=extra.tick//1920
        detail=f"Ô {i+1}, phách 1 · {a.labels[i]} → {b.labels[i]}. Thêm {names[extra.pitch%12]} (MIDI {extra.pitch})."
    elif group=="Trap":
        velocities=sorted({n.velocity for n in b.notes if n.channel==9 and n.pitch==42})
        detail="Hi-hat B dài 80 tick, velocity "+"/".join(map(str,velocities))+". "+[
            "Phách 4 có bốn nhát cách nhau 120 tick.",
            "Onset vẫn cách 240 tick. Nghe độ nhún khi giữ nguyên lưới.",
            "Phách 3 nghỉ trọn 480 tick."][focus-1]
    elif group=="Pop":
        detail=["B ngân 320 tick rồi nghỉ 160 tick mỗi phách.",
                "B vào ở tick 720 thay vì 960, sớm nửa phách. Sau lần đầu nghỉ 120 tick.",
                "B nghỉ 480 tick cuối ô."][focus-1]
    else:
        detail="So từng bè từ thấp lên cao, giữ nguyên âm trầm." if focus==1 else "Cả ba nốt kết thúc cùng lúc."
    return question,detail+" "+lesson(style,focus,a.bars)
