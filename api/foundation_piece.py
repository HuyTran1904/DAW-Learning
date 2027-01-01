"""Small four-layer assignment. Grid evidence is not inferred from stereo audio."""
from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import Field, model_validator

from .classroom import Conflict, Model, Note
from .song38 import Notebook
from .selfstudy import WaveProof

Degree = Annotated[int, Field(ge=0,le=7)]
Beats = Annotated[list[Degree], Field(min_length=4,max_length=4)]


class PracticeClip(Model):
    version: Literal[1] = 1
    source_tonic: int | None = Field(default=None,ge=0,le=11)
    source_minor: bool | None = None
    source_degree: Degree = 0
    layer: Literal["rhythm","voicing","line"]
    notes: list[Note] = Field(min_length=1, max_length=32)

    @model_validator(mode="after")
    def valid_bar(self) -> "PracticeClip":
        for n in self.notes:
            if n.tick+n.length>1920 or n.velocity==0:
                raise ValueError("Sự kiện vượt ô hoặc câm")
            if (self.layer=="rhythm") != (n.track in ("Kick","Clap","HiHat")):
                raise ValueError("Sai lớp")
        return self


class PieceBar(Model):
    interpretation: str = Field(default='',max_length=200)
    inversion: int = Field(default=0, ge=0, le=2)
    accent: int = Field(default=0, ge=0, le=4)
    kick: int = Field(ge=0,le=15)
    clap: int = Field(ge=0,le=15)
    bass: Beats
    harmony: Degree
    melody: Beats
    clip: PracticeClip | None = None


class PieceData(Model):
    milestone: int = Field(default=0,ge=0,le=5)
    reflection: str = Field(default="",max_length=500)
    self_listened: bool = False
    bars: list[PieceBar] = Field(min_length=16,max_length=16)
    tonic: Literal[0,2,5,7,9]
    minor: bool
    bpm: int = Field(ge=60,le=160)
    cursor: int = Field(ge=0,le=15)
    support: Literal["blank","four","eight","guided"]
    rationale: str = Field(max_length=500)
    repair: str = Field(max_length=500)
    change_bar: int = Field(ge=1,le=16)
    compared: bool
    fl: bool
    checked: bool
    wave: WaveProof | None
    matches: bool
    transition: int = Field(default=9, ge=2, le=16)


class PieceWrite(Notebook):
    operation: str = Field(pattern=r"^[a-f0-9-]{36}$")
    revision: int = Field(ge=0)
    submitted: bool
    data: PieceData


class PieceEvidence(Model):
    title: str
    detail: str
    lesson: str
    observed: bool
    focus: int = 1


class FoundationGoal(Model):
    title: str
    aim: str
    facts: str
    remedy: str
    unit: str
    focus: int
    length: int
    observed: bool


class PieceTake(Model):
    revision: int
    saved: str
    submitted: bool
    data: PieceData
    evidence: list[PieceEvidence]
    milestones: list[FoundationGoal]
    reports: list[str]


def layer_value(b: PieceBar, title: str) -> tuple:
    hit = b.accent and (b.kick|b.clap)&(1<<(b.accent-1))
    data = {"Trống":(b.kick,b.clap,b.accent if hit else 0), "Bass":tuple(b.bass),
            "Hòa âm":(b.harmony,b.inversion if b.harmony else 0),"Giai điệu":tuple(b.melody)}[title]
    if b.clip and {"rhythm":"Trống","line":"Giai điệu","voicing":"Hòa âm"}[b.clip.layer]==title:
        return (*data,tuple(sorted((n.tick,n.pitch,n.length,n.velocity,n.track) for n in b.clip.notes)))
    return data


LAYERS = ["Trống","Bass","Hòa âm","Giai điệu"]


def changed(a: PieceBar,b: PieceBar) -> bool:
    return any(layer_value(a,k)!=layer_value(b,k) for k in LAYERS)


def scale_of(d: PieceData) -> list[int]:
    return [d.tonic+i for i in ([0,2,3,5,7,8,10] if d.minor else [0,2,4,5,7,9,11])]


def voiced(d: PieceData, b: PieceBar) -> list[int]:
    scale=scale_of(d)
    pitches=set()
    if b.harmony:
        for j,offset in enumerate((0,2,4)):
            i=b.harmony-1+offset
            pitches.add(48+scale[i%7]+12*(i//7+int(j<b.inversion)))
    if b.clip and b.clip.layer=="voicing":
        pitches.update(n.pitch for n in b.clip.notes)
    return sorted(pitches)


def degree_of(d: PieceData, b: PieceBar) -> int:
    if b.clip and b.clip.layer=="voicing" and len({n.tick for n in b.clip.notes})>1:
        return 0
    pcs={n%12 for n in voiced(d,b)}
    scale=scale_of(d)
    return next((j+1 for j in range(7)
                 if pcs=={scale[(j+offset)%7]%12 for offset in (0,2,4)}),0)


def melody_events(d: PieceData, b: PieceBar) -> list[tuple[int,int]]:
    notes={(j*480,60+scale_of(d)[x-1]) for j,x in enumerate(b.melody) if x}
    if b.clip and b.clip.layer=="line":
        notes.update((n.tick,n.pitch) for n in b.clip.notes)
    return sorted(notes)


def drum_events(b: PieceBar) -> list[tuple[int,int,int]]:
    # A clip takes precedence over the same onset in the same drum voice.
    hits: dict[tuple[str,int,int],tuple[int,int,int]] = {}
    if b.clip and b.clip.layer=="rhythm":
        for n in b.clip.notes:
            hits.setdefault((n.track,n.pitch,n.tick),(n.tick,n.length,n.velocity))
    for track,pitch,mask,strong,normal in (("Kick",36,b.kick,110,80),("Clap",39,b.clap,105,76)):
        for j in range(4):
            if mask & (1<<j):
                hits.setdefault((track,pitch,480*j),(480*j,200,strong if b.accent==j+1 else normal))
    return sorted(hits.values())


def clip_report(d: PieceData, b: PieceBar) -> str:
    if not b.clip:
        return ""
    if b.clip.layer=="voicing":
        actual=degree_of(d,b)
        root=f"Bậc {actual}" if actual else "Chưa rõ bậc · thử tách khối hoặc ghi cách hiểu"
        mismatch=b.clip.source_tonic is not None and (b.clip.source_tonic!=d.tonic or
                 b.clip.source_minor!=d.minor or b.clip.source_degree!=actual)
        return (f"{root} · đáy MIDI {min(voiced(d,b))}. "+
                ("Ngữ cảnh khác nhãn nguồn. Phím nhập giữ nguyên. " if mismatch else "")+
                ("Tự khai · "+b.interpretation if b.interpretation else ""))
    if b.clip.layer=="line":
        notes=melody_events(d,b)
        off=[t for t,p in notes if p%12 not in {x%12 for x in scale_of(d)}]
        return f"Giai điệu · {len(notes)} lần đặt. "+(f"Ngoài giọng ở xung {off}. Nghe điểm đến." if off else "Các nốt thuộc giọng.")
    return "Trống · nghe khoảng nghỉ và so lực từng cú."


def assess(d: PieceData, prior: PieceData | None) -> list[PieceEvidence]:
    bars=d.bars
    active=[i+1 for i,b in enumerate(bars) if b.clip or b.kick or b.clap or b.harmony or any(b.bass+b.melody)]
    split=d.transition-1
    pairs=[(i%split,i) for i in range(split,16)]
    changes=[j+1 for i,j in pairs if changed(bars[i],bars[j])]
    breaks = []
    start = 1
    for n in active + [17]:
        if n - start >= 4:
            breaks.append((start,n-1))
        start = n+1
    different=bool(changes and active and min(active)<=split<max(active) and not breaks)
    repeated=[j+1 for _,j in pairs if j+1 not in changes and j+1 in active]
    out=[]

    def row(name:str, detail:str, lesson:str, ok:bool, focus:int=1)->None:
        out.append(PieceEvidence(title=name,detail=detail,lesson=lesson,observed=ok,focus=focus))

    silent = ", ".join(f"{a}–{b}" for a,b in breaks)
    detail = f"{len(active)}/16 ô có sự kiện. Lặp nguyên ở phần hai · {', '.join(map(str,repeated)) or 'không có'}. "
    if breaks:
        detail += f"Nghỉ dài ở ô {silent}. Nghe từ trước khoảng nghỉ, ghi ý đồ trong phần sửa hoặc thêm một câu đáp."
    elif not different:
        detail += f"So ô 1 và {d.transition}. Thử đổi điểm nhấn hoặc chọn lớp khác để tạo tương phản."
    else:
        detail += f"Nghe từ ô {d.transition-1} để kiểm chuyển phần."
    row("Cấu trúc",detail,"F04.08",different, max(1,breaks[0][0]-1) if breaks else d.transition-1)
    suggestions = {
        "Trống": "thay một điểm nhấn",
        "Bass": "thử một nốt nối trước phách mạnh",
        "Hòa âm": "đổi thế đảo và nghe bè dưới",
        "Giai điệu": "đổi nốt kết và giữ nguyên nhịp",
    }
    for title,unit in zip(LAYERS,["F04.05","F04.06","F03.02","F03.06"]):
        positions=[i+1 for i,b in enumerate(bars) if any(layer_value(b,title))]
        diffs = [j+1 for i,j in pairs if layer_value(bars[i],title)!=layer_value(bars[j],title)]
        if not positions:
            row(title,"Lưới chưa có lớp này. Thử đặt một tiếng ở ô 1 rồi nghe cùng các lớp khác.",unit,False)
            continue
        content = "Lưới có sự kiện ở ô " + ", ".join(map(str,positions)) + ". "
        if diffs:
            content += "Khác phần đầu ở ô " + ", ".join(map(str,diffs)) + "."
            focus = diffs[0]
        else:
            match = next(((i+1,j+1) for i,j in pairs if j+1 in positions), None)
            if match:
                start,focus = match
                content += (f"So với ô {start}, ô {focus} chưa có thay đổi. "
                            f"Thử {suggestions[title]} hoặc giữ lớp này để làm mốc.")
            else:
                focus = positions[0]
                content += "Các ô này nằm ngoài đoạn đối chiếu. Nghe lại trước khi chọn điểm chuyển."
        row(title,content,unit,True,focus)
    degrees=[degree_of(d,b) for b in bars]
    progression=[n for n in degrees if n]
    row("Chuyển hợp âm",f"{len(set(progression))} bậc khác nhau · "+
        ("đã ghi lý do, chờ người nghe" if d.rationale.strip() else "cần ghi lý do"),"F03.03",
        len(set(progression))>1 and bool(d.rationale.strip()),next((n+1 for n in range(1,16) if degrees[n] and degrees[n]!=degrees[n-1]),1))
    i=d.change_bar-1
    revised=prior is not None and changed(prior.bars[i],bars[i])
    row("Tự sửa",f"Ô {i+1} · "+("lưới khác A" if revised else "chưa thấy thay đổi so với A")+
        (" · tự báo đã nghe A/B" if d.compared else " · cần nghe A/B"),"F03.09",bool(d.compared and revised and d.repair.strip()),i+1)
    w=d.wave
    row("Bản xuất", (f"{w.seconds:.2f} s · đỉnh {w.peak:.3f} · "+
        ("khớp WAV dựng từ lưới" if d.matches else "chưa khớp lưới") if w else "Chưa đo WAV")+
        (" · tự báo đã nghe lại" if d.checked else " · cần nghe lại"),"F05.09",
        bool(w and w.peak and abs(w.seconds-3840/d.bpm)<.01 and d.matches and d.checked))
    return out


def milestones(d: PieceData, prior: PieceData | None, evidence: list[PieceEvidence]) -> list[FoundationGoal]:
    bars=d.bars
    out=[]
    def item(title:str,aim:str,facts:str,repair:str,unit:str,focus:int,length:int,ok:bool) -> None:
        out.append(FoundationGoal(title=title,aim=aim,facts=facts,remedy=repair,unit=unit,
                             focus=focus,length=length,observed=ok))

    drums=[i+1 for i,b in enumerate(bars[:8]) if any(layer_value(b,"Trống"))]
    accents=[]
    gaps=[]
    for j,b in enumerate(bars[:8],1):
        hits=drum_events(b)
        if (b.accent and any(t==(b.accent-1)*480 and v>=105 for t,_,v in hits)) or (hits and max(h[2] for h in hits)-min(h[2] for h in hits)>=12):
            accents.append(j)
        if any(not any(t<beat+480 and t+length>beat for t,length,_ in hits) for beat in range(0,1920,480)):
            gaps.append(j)
    i=next((n for n in range(1,9) if n not in drums),8)
    item("Vòng trống","Giữ phách qua tám ô. Tạo một khoảng nghỉ và đổi một điểm nhấn.",
         f"Trống ở {len(drums)}/8 ô. Nhấn ở ô {accents or '—'}. Ô có phách trống trên lưới {gaps or '—'}.",
         f"Ô {i} · đặt kick, chừa một phách rồi vào Viết câu để nhấn cú khác. Nghe lại từ ô trước.",
         "F01.04",i,8,bool(len(drums)==8 and gaps and accents))
    melodic=[i+1 for i,b in enumerate(bars[:4]) if melody_events(d,b)]
    end=melodic[-1] if melodic else 2
    def last(data:PieceData)->int:
        notes=melody_events(data,data.bars[end-1])
        if not notes or len({n for t,n in notes if t==notes[-1][0]})!=1:
            return 0
        return notes[-1][1]
    old=last(prior) if prior else 0
    new=last(d)
    in_key=all(p%12 in {s%12 for s in scale_of(d)} for b in bars[:end] for _,p in melody_events(d,b))
    item("Câu hai đến bốn ô","Viết theo bậc. Lưu A, đổi nốt kết, ghi ô sửa và nghe lại.",
         f"Có giai điệu ở ô {melodic or '—'}. Kết MIDI ô {end} · {old or '—'} → {new or '—'}.",
         f"Ô {end} · thử kết bậc 1 rồi 2. Lưu một bản trước khi đổi và chỉ đúng ô sửa.",
         "F02.10",end,end,bool(in_key and len(melodic)>=2 and old and new and old!=new and end==d.change_bar))
    chords=[degree_of(d,b) for b in bars[:4]]
    low=[i+1 for i,b in enumerate(bars[:4]) if any(b.bass)]
    common=[]
    for j,(a,b) in enumerate(zip(chords,chords[1:]),1):
        if a and b and a!=b:
            shared=sorted({(a+i-1)%7+1 for i in (0,2,4)} & {(b+i-1)%7+1 for i in (0,2,4)})
            held=sorted(set(voiced(d,bars[j-1])) & set(voiced(d,bars[j])))
            if shared:
                common.append(f"{j}→{j+1} chung bậc {shared}, cùng phím MIDI {held or '—'}")
    i=next((n for n in range(1,5) if not chords[n-1] or n not in low),2)
    item("Đệm bốn ô","Dựng hai hợp âm, chọn bass, giải thích việc giữ hoặc thay nốt chung.",
         f"Nền {chords}. Bass ở ô {low or '—'}. "+". ".join(common),
         f"Ô {i} · thử một bậc khác có chung nốt. So bè đáy với bass riêng.",
         "F03.03",i,4,bool(all(chords) and len(low)==4 and common))
    present=[k for k in LAYERS if any(any(layer_value(b,k)) for b in bars[:8])]
    edits=[i+1 for i,b in enumerate(bars[:8]) if prior and changed(prior.bars[i],b)]
    i=next((n for n in range(1,9) if not any(any(layer_value(bars[n-1],k)) for k in LAYERS)),min(8,d.change_bar))
    item("Bốn lớp trong tám ô","Chọn hai lớp để nghe riêng. Lưu A, sửa một điểm và chỉ ô thay đổi.",
         f"Lớp xuất hiện · {', '.join(present) or '—'}. Khác A tại {edits or '—'}.",
         f"Ô {i} · so kick riêng với bass riêng, thử dời một nốt rồi chọn đúng ô sửa.",
         "F04.06",i,8,len(present)==4 and d.change_bar in edits and
         all(any(any(layer_value(b,k)) for k in LAYERS) for b in bars[:8]))
    missing=next((e for e in evidence if not e.observed),None)
    item("Bản hai phần","Tạo tương phản. So A/B, xuất WAV và nghe lại tệp đã chọn.",
         evidence[0].detail+" "+evidence[-1].detail,missing.detail if missing else "Thử so bản trên loa khác.",
         missing.lesson if missing else "F05.10",missing.focus if missing else 9,16,missing is None)
    different=bool(prior and (prior.bpm,prior.tonic,prior.minor)!=(d.bpm,d.tonic,d.minor))
    item("Đổi chất liệu","Lưu bản gốc. Đổi giọng hoặc BPM rồi tự viết lại một ô.",
         ("Đã đổi giọng hoặc BPM. " if different else "Chưa thấy đổi giọng hoặc BPM. ")+
         f"Ô chọn · {d.change_bar}.","Đổi tốc độ rồi thử một câu đáp khác, nghe cả hai phiên bản.",
         "F03.08",d.change_bar,16,bool(different and prior and changed(prior.bars[d.change_bar-1],bars[d.change_bar-1]) and evidence[0].observed))
    return out


def inspect_pieces(db: sqlite3.Connection) -> int:
    total=0
    for profile,project,revision,op,body in db.execute("SELECT profile,project,revision,operation,body FROM foundation_piece"):
        item=PieceWrite.model_validate_json(body)
        if (item.profile,item.project,item.revision+1,item.operation)!=(profile,project,revision,op):
            raise ValueError("Broken piece history")
        total+=1
    return total


def pieces(path:Path, key:Notebook)->list[PieceTake]:
    side=path.with_name(path.name+".songs.sqlite3")
    args=(key.profile,key.project)
    writing=isinstance(key,PieceWrite)
    if not side.exists() and not writing:
        return []
    with closing(sqlite3.connect(side,timeout=3)) as db,db:
        db.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
        if isinstance(key,PieceWrite):
            db.execute("""CREATE TABLE IF NOT EXISTS foundation_piece(
                profile TEXT,project TEXT,revision INTEGER,operation TEXT,body TEXT,
                saved TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(profile,project,revision),
                UNIQUE(profile,project,operation))""")
            found=db.execute("SELECT body FROM foundation_piece WHERE profile=? AND project=? AND operation=?",
                             (*args,key.operation)).fetchone()
            if found:
                if PieceWrite.model_validate_json(found[0])!=key:
                    raise Conflict()
            else:
                latest=db.execute("SELECT max(revision) FROM foundation_piece WHERE profile=? AND project=?",args).fetchone()[0]
                if (latest or 0)!=key.revision:
                    raise Conflict()
                db.execute("INSERT INTO foundation_piece(profile,project,revision,operation,body) VALUES(?,?,?,?,?)",
                           (*args,key.revision+1,key.operation,key.model_dump_json()))
        elif not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='foundation_piece'").fetchone():
            return []
        history=[]
        previous=sent=None
        for revision,saved,body in db.execute("SELECT revision,saved,body FROM foundation_piece WHERE profile=? AND project=? ORDER BY revision",args):
            item=PieceWrite.model_validate_json(body)
            evidence=assess(item.data,sent or previous)
            history.append(PieceTake(revision=revision,saved=saved+"Z",submitted=item.submitted,
                                     data=item.data,evidence=evidence,
                                     reports=[clip_report(item.data,b) for b in item.data.bars],
                                     milestones=milestones(item.data,sent or previous,evidence)))
            previous=item.data
            if item.submitted:
                sent=item.data
        return history


def piece_router(path:Path)->APIRouter:
    router=APIRouter(prefix="/foundation")

    @router.post("/piece")
    def read(item:Notebook)->list[PieceTake]:
        return pieces(path,item)

    @router.put("/piece")
    def save(item:PieceWrite)->list[PieceTake]:
        return pieces(path,item)

    return router
