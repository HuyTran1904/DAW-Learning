"""Bounded four-bar score comparisons. No genre score or instrument inference."""
from __future__ import annotations
from io import BytesIO
from struct import error as StructError
from typing import Literal
import mido
from pydantic import BaseModel
from .practice_score import Note,Score
from .style66 import pair
from .evidence12 import MetricPair, Direction
from .onsets import align, describe

Goal=Literal["voices","hats","hook"]
JOBS={"voices":("R&B",1),"hats":("Trap",1),"hook":("Modern Pop",2)}
GOOD={"voices":"Giữ bass và đưa ba bè về thế gần của bản đích.",
      "hats":"Giữ móc đơn và chia đều phách 4 cuối thành bốn tiếng hi-hat.",
      "hook":"Đưa lần đánh thứ hai ở ô 4 lên nửa sau phách 2."}


class Finding(BaseModel):
    id:str
    bar:int
    a:int
    b:int|None
    unit:str
    detail:str
    check:str
    direction:Direction="unknown"
    metric:MetricPair|None=None

    def bind(self,kind:Goal,revision:str,expressive:bool=False)->None:
        self.metric=MetricPair(id=kind+"."+self.id,finding=self.id,region=f"ô {self.bar}",
            revision=revision,criterion=GOOD[kind],unit=self.unit,a=self.a,b=self.b,
            target=0,rule="describe" if expressive else "target")
        self.direction=self.metric.direction(revision=revision,unit=self.unit)


def references(kind:Goal)->tuple[Score,Score]:
    return pair(*JOBS[kind],"D",False,120,4,False)


def decode(raw:bytes)->tuple[Note,...]:
    if len(raw)>524288 or not raw.startswith(b"MThd"):
        raise ValueError("Cần MIDI chuẩn, tối đa 512 KiB.")
    try:
        song=mido.MidiFile(file=BytesIO(raw))
    except (EOFError,OSError,ValueError,TypeError,LookupError,OverflowError,StructError,IndexError) as exc:
        raise ValueError("Tệp MIDI hỏng.") from exc
    ppq=song.ticks_per_beat
    if song.type not in (0,1) or ppq<=0 or len(song.tracks)>64:
        raise ValueError("Cần MIDI loại 0 hoặc 1 với PPQ dương và tối đa 64 track.")
    tempo=meter=False
    events=[]
    for track in song.tracks:
        tick=0
        live={}
        for m in track:
            tick+=m.time
            if tick>16*ppq:
                raise ValueError("Chỉ xuất bốn ô từ đầu ô 1.")
            if m.type=="time_signature":
                if (m.numerator,m.denominator)!=(4,4):
                    raise ValueError("Giữ 4/4.")
                meter |= tick==0
            if m.type=="set_tempo":
                if m.tempo!=500000:
                    raise ValueError("Giữ 120 BPM suốt bài.")
                tempo |= tick==0
            if (m.type=="control_change" and m.control==64 and m.value>=64) or m.type=="pitchwheel":
                raise ValueError("Tắt sustain và pitch bend trước khi so vị trí và độ dài nốt.")
            if m.type not in ("note_on","note_off"):
                continue
            key=m.channel,m.note
            t=round(tick*480/ppq)
            if m.type=="note_on" and m.velocity:
                if key in live:
                    raise ValueError("Nốt chồng cùng kênh.")
                live[key]=t,m.velocity
            else:
                if key not in live:
                    raise ValueError("Thiếu đầu nốt.")
                start,velocity=live.pop(key)
                if t<=start or len(events)>=256:
                    raise ValueError("Nốt quá ngắn hoặc bài quá dày.")
                events.append(Note(start,t-start,m.note,velocity,m.channel))
        if live:
            raise ValueError("Thiếu cuối nốt.")
    if not meter or not tempo or not events:
        raise ValueError("Cần nốt, 4/4 và 120 BPM từ tick 0.")
    return tuple(sorted(events,key=lambda n:(n.tick,n.channel,n.pitch)))


def measure(kind:Goal,events:tuple[Note,...],triplet:bool=False)->dict[str,tuple[int,int,str,str,str]]:
    target=references(kind)[1].notes
    def channel(items:tuple[Note,...],c:int)->list[Note]:
        return [n for n in items if n.channel==c]
    if channel(events,1)!=channel(target,1):
        raise ValueError("Chưa đủ dữ liệu căn chỉnh. Giữ nguyên bass kênh 2, kiểm tra mốc đầu.")
    if any(n.channel not in (0,1,9) for n in events):
        raise ValueError("Chỉ giữ các kênh 1, 2, 10 theo mẫu.")
    if kind=="hats":
        if triplet not in (True,False):
            raise ValueError("Chọn cách chia phách.")
        if not any(n.channel==9 and n.pitch==42 for n in events):
            raise ValueError("Thiếu hi-hat 42 kênh 10.")
    elif channel(events,9)!=channel(target,9):
        raise ValueError("Giữ nền trống của bài mẫu.")
    matched = []
    if kind == "hats":
        grid = list(range(0, 7200, 240)) + list(range(7200, 7680, 160 if triplet else 120))
        matched = align(grid, [n.tick for n in events if n.channel == 9 and n.pitch == 42], 60)
    rows={}
    prev=[]
    for i in range(4):
        lo=i*1920
        def bar(items:tuple[Note,...])->list[Note]:
            return [n for n in items if lo<=n.tick<lo+1920]
        notes=bar(channel(events,0))
        goal=bar(channel(target,0))
        prefix=f"b{i+1}-"
        if kind=="voices":
            if len(notes)!=3 or any(n.tick!=lo for n in notes):
                raise ValueError("Cần ba bè cùng vào phách đầu mỗi ô. Không tự ghép khi đổi số bè.")
            common=len({n.pitch for n in notes}&{n.pitch for n in prev})
            for j,(n,g) in enumerate(zip(notes,goal,strict=True)):
                move=f"Di chuyển {n.pitch-prev[j].pitch:+} bán âm, {common} nốt chung với ô trước." if prev else "Mốc đầu."
                rows[prefix+f"v{j+1}"]=(i+1,n.pitch-g.pitch,"bán âm",
                    f"Bè {j+1} từ thấp lên · MIDI {n.pitch}, đích {g.pitch}. {move}",
                    "Trong Piano roll, đối chiếu từng bè từ thấp lên. Giữ bass rồi nghe lại chỗ nối hai ô.")
            prev=notes
        elif kind=="hats":
            hs=[n for n in bar(channel(events,9)) if n.pitch==42]
            ticks=[n.tick-lo for n in hs]
            expected=list(range(0,1440,240))+list(range(1440,1920,(160 if triplet else 120) if i==3 else 240))
            error, timing = describe([p for p in matched if lo <= p.anchor < lo + 1920], 480, 120)
            exact=len(set(ticks)^set(expected))+len(ticks)-len(set(ticks))
            gaps=[y-x for x,y in zip(ticks,ticks[1:])]
            tail=max((n.tick+n.length-lo for n in hs),default=0)
            rows[prefix+"grid"]=(i+1,error,"nhát lệch, thiếu hoặc thừa",
                f"{timing} Lưới tuyệt đối cũ · {exact} vị trí sai khác. {len(ticks)} nhát · phách 4 {[t-1440 for t in ticks if t>=1440]} tick. Khoảng cách {gaps} tick. "
                f"Velocity {[n.velocity for n in hs]}. Nghỉ cuối ô {max(0,1920-tail)} tick.",
                "Solo hi-hat trong Piano roll, đếm tiếng theo phách. Đối chiếu các tick "+str(expected)+".")
        else:
            if len(goal)!=len(notes) or any((n.pitch,n.length)!=(g.pitch,g.length) for n,g in zip(notes,goal,strict=True)):
                raise ValueError("Cần đúng phần đệm mẫu và hai hợp âm ngắn ở ô 4.")
            if any(n.tick!=lo for n in notes[:3]) or (i==3 and len({n.tick for n in notes[3:]})!=1):
                raise ValueError("Kiểm tra mốc đầu và giữ các bè cùng vào.")
            diff=notes[-1].tick-goal[-1].tick
            gap=notes[-1].tick-lo-notes[0].length
            if i==3 and gap<0:
                raise ValueError("Hai lần đánh đang chồng nhau.")
            timing=("sớm" if diff<0 else "trễ")+f" {abs(diff)*500/480:g} ms" if diff else "khớp"
            rows[prefix+"entry"]=(i+1,diff,"tick",
                f"Vào ở tick {notes[-1].tick-lo}, {timing}."+(f" Nghỉ {gap} tick giữa hai lần." if i==3 else " Một hợp âm ngân."),
                "Trong Piano roll, so ba ô đầu với ô 4. Đếm 1 và 2 và 3 và 4 và, kiểm lần hai ở tick 720.")
    return rows


def compare(kind:Goal,a:tuple[Note,...],b:tuple[Note,...]|None,triplet:bool=False)->list[Finding]:
    first=measure(kind,a,triplet)
    second=measure(kind,b,triplet) if b else {}
    return [Finding(id=k,bar=bar,a=value,b=second[k][1] if b else None,unit=unit,
                    detail="A · "+detail+(" B · "+second[k][3] if b else ""),check=check)
            for k,(bar,value,unit,detail,check) in first.items()]
