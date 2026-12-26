"""File-only submission endpoint. Never accepts paths or model results."""
from dataclasses import asdict, replace
from typing import Literal
import hashlib
import json

import numpy as np
from pydantic import Field

from coach.arrangement_map import SectionName, SectionLevel, arrangement_map
from coach.music_readings import Finding, degree, harmony_readings, melodic_readings, rhythm_readings
from coach.style_study import Criterion, criteria
from coach.audio import analyze,inspect_audio,MAX_UPLOAD_BYTES
from coach.genre_checks import listening_checks
from coach.groove_review import Strike, _pair
from coach.midi_reference import melody, midi_voices
from coach.musical_analysis import pitch_contour, score_intervals
from coach.stems import summarize,timed_checks
from coach.studio_review import grid,contrast,voicings,timing_trend,chord_choices
from .classroom import Model
from .mix_coach import CoachClip,previews


ReviewKind=Literal["groove","reference","melody","voicing","lowend","vocal","arrangement"]


class ReviewContext(Model):
    kind: ReviewKind
    genre: str=Field(default="",max_length=60)


class Marker(Model):
    name: SectionName
    start: float=Field(ge=0,le=300,allow_inf_nan=False)


class Submission(ReviewContext):
    markers: list[Marker]=Field(default_factory=list,max_length=32)
    lane: int=Field(default=36,ge=0,le=127)
    division: int=Field(default=2,ge=1,le=4)
    swing: float=Field(default=0,ge=0,le=.75)
    delay: float=Field(default=0,ge=-250,le=250)
    origin: float=Field(default=0,ge=0,le=900)
    hook: float=Field(default=4,ge=0,le=900)
    length: float=Field(default=4,ge=.5,le=30)
    aligned: bool=False
    key: str=Field(default="",pattern=r"^(?:|(?:[A-G]|[ACDFG]#) (?:major|minor))$")


class StrikeReading(Model):
    bar:int
    beat:float
    time:float
    goal:float
    delta:float
    velocity:int
    duration:float
    lane:int


class ReviewMetric(Model):
    kind: ReviewKind
    target: str
    setup: str
    value: float=Field(allow_inf_nan=False)
    used: int
    total: int
    extra: int=0


def metric(kind: ReviewKind, setup: str, basis: object, value: float, used: int, total: int,
           extra: int=0) -> ReviewMetric:
    """Group like targets, excluding the input filenames, raw notes, recordings and identity."""
    key=json.dumps([1,kind,basis],separators=(",",":"),allow_nan=False)
    return ReviewMetric(kind=kind,target=hashlib.sha256(key.encode()).hexdigest(),
                        setup=setup,value=round(float(value),4),used=used,total=total,extra=extra)


class Guidance(Model):
    listen: str
    criteria: list[Criterion]


from coach.gemini11 import Audit
from coach.teaching11 import TeachingPlan


class ReviewResult(Model):
    cloud: Audit | None = None
    lesson11: TeachingPlan | None = None
    sections: list[SectionLevel]=[]
    section_rate: int=0
    curve: list[float|None]=[]
    criteria: list[Criterion]=[]
    findings: list[Finding]=[]
    metric: ReviewMetric | None=None
    evidence:str
    limitation:str
    action:str
    listen:str
    hits:list[StrikeReading]=[]
    clips:list[CoachClip]=[]
    window:list[float]=[]
    chords:list[str]=[]
    tuning:list[float | None]=[]


def listening_prompt(q: ReviewContext) -> str:
    prompts=list(listening_checks("pocket" if q.kind in {"groove","reference"} else q.kind,[q.genre]).values())
    return " ".join(prompts[:2]) or "Nghe lại bản gốc rồi bản thử. Bạn muốn giữ thay đổi nào?"


def guidance(q: ReviewContext) -> Guidance:
    return Guidance(listen=listening_prompt(q),criteria=criteria(q.kind,q.genre))


def review(q: Submission, a: bytes, b: bytes=b"") -> ReviewResult:
    if not a or max(len(a),len(b))>MAX_UPLOAD_BYTES:
        raise ValueError("Kích thước không hợp lệ.")
    guide=guidance(q)
    if q.markers:
        if q.kind!="arrangement" or b:
            raise ValueError("Mốc chỉ dùng cho một bản phối.")
        sections,curve,findings=arrangement_map(a,[(m.name,m.start) for m in q.markers])
        return ReviewResult(section_rate=inspect_audio(a).rate,sections=sections,curve=curve,findings=findings,
            evidence=f"{len(sections)} phần theo mốc đã chọn · {sections[-1].end:.3f} s · RMS từng nửa giây.",
            limitation="Tính từ năng lượng mẫu trên các kênh. RMS không cho biết cảm nhận âm lượng hay số nhạc cụ. Muốn kiểm tra mật độ, cần stem hoặc MIDI từng bè.",
            action="Nghe qua từng mốc và đánh dấu bè nào vào hoặc rời bản phối. Thử tắt riêng bè đó rồi so hai lượt ở cùng mức.",
            listen=guide.listen,criteria=guide.criteria)
    if q.kind in {"voicing","groove"} and len(a)>512*1024:
        raise ValueError("MIDI tối đa 512 KiB.")
    if q.kind in {"reference","melody"} and (not q.aligned or not b or len(b)>512*1024):
        raise ValueError("Cần mẫu MIDI cùng mốc.")
    if q.kind=="reference":
        played,goals=[grid(raw,q.lane,1,0,0) for raw in (a,b)]
        if max(len(played),len(goals))>1024:
            raise ValueError("Tách đoạn ngắn hơn.")
        def strikes(rows: list) -> list[Strike]:
            return [Strike(r.lane,r.time,r.velocity,r.bar,i) for i,r in enumerate(rows)]
        pairs=_pair(strikes(goals),strikes(played),.120)
        missed=sum(p.played is None for p in pairs)
        extra=sum(p.goal is None for p in pairs)
        hits=[]
        unmatched=[]
        accents=[]
        for p in pairs:
            if p.goal is None or p.played is None:
                item=p.goal or p.played
                unmatched.append(f"{p.status} · {item.time:.3f} s")
                continue
            hit=played[p.played.step]
            accents.append((hit.velocity-p.goal.velocity,hit.time,p.goal.velocity,hit.velocity))
            hits.append(StrikeReading(**asdict(replace(hit,goal=p.goal.time,delta=p.ms))))
        velocity=""
        if accents:
            diff,when,target,actual=max(accents,key=lambda a:abs(a[0]))
            velocity=(f" Chênh lệch velocity lớn nhất theo trị tuyệt đối tại {when:.3f} s"
                      f" · chơi {actual}, đích {target}, lệch {diff:+d}.")
        return ReviewResult(evidence=f"{len(hits)}/{len(goals)} đích ghép được · {missed} thiếu · {extra} thừa."+velocity,
            hits=hits,chords=unmatched,listen=guide.listen,criteria=guide.criteria,
            metric=metric(q.kind,f"Lane {q.lane} · ±120 ms",
                          [q.lane,[(r.time,r.velocity) for r in goals]],
                          float(np.median([abs(r.delta) for r in hits])),len(hits),len(goals),extra)
                   if hits else None,
            limitation="Ghép một lần mỗi nốt cùng lane trong ±120 ms theo tempo từng tệp. Ô và phách là lưới gần nhất của bản chơi. Ngoài ngưỡng có thể bị tính thành thiếu và thừa. Velocity là lực nhấn MIDI, độ lớn nghe được còn tùy nhạc cụ.",
            action="Trong Piano Roll, nghe tiếng click ở thời điểm đích rồi so nốt chơi. Trước khi dịch nốt hãy kiểm tra mốc xuất. Thử riêng lực nhấn của mẫu trên bản sao với cùng bộ tiếng, rồi nghe lại trước khi quyết định giữ thay đổi.")
    if q.kind=="melody":
        voices=midi_voices(b)
        info=inspect_audio(a)
        if len(voices)!=1 or info.channels!=1 or info.seconds>30:
            raise ValueError("Cần bè đơn âm một kênh tối đa 30 giây.")
        notes=melody(next(iter(voices.values())))
        if len(notes)>512 or notes[-1][1]>info.seconds+.001:
            raise ValueError("Kiểm tra vùng tham chiếu.")
        report=analyze(a)
        frames=pitch_contour(report)
        scores=score_intervals(frames,notes)
        values=[]
        lines=[]
        for row in scores:
            lo,hi=row["start_s"],row["end_s"]
            pitches=[r["f0_hz"] for r in frames if lo+.032<=r["time_s"]<hi-.032]
            stable=(len(pitches)>=max(3,(hi-lo)/.064) and
                    np.ptp(1200*np.log2(pitches))<80)
            value=row["median_cents"] if stable else None
            values.append(value)
            label="Chưa đủ dữ liệu" if value is None else f"{value:+.1f} cent"
            lines.append(f"{lo:.3f}–{hi:.3f} s · MIDI {row['midi']} · {label}")
        measured=[i for i,v in enumerate(values) if v is not None]
        first=max(measured,key=lambda i:abs(values[i])) if measured else 0
        lo,hi,_=notes[first]
        hi=min(info.seconds,hi)
        return ReviewResult(evidence=f"Ước lượng được {len(measured)}/{len(notes)} nốt · 100 cent là một bán cung.",
            findings=melodic_readings(notes),tuning=values,chords=lines,listen=guide.listen,criteria=guide.criteria,window=[lo,hi] if measured else [],
            metric=metric(q.kind,"Giọng đơn · MIDI đích",notes,
                          float(np.median([abs(v) for v in values if v is not None])),len(measured),len(notes))
                   if measured else None,
            clips=previews([report],lo,hi,False) if measured else [],
            limitation="Chỉ dùng giọng đơn khô. So trung vị khung hữu thanh với MIDI. Có thể nhầm quãng tám. Bỏ qua vùng ít khung hoặc dao động mạnh. Luyến có thể có chủ ý.",
            action="Nghe riêng nốt ngân, hát lại với âm đích trên phím rồi so trước khi chỉnh cao độ.")
    if q.kind=="groove":
        rows=grid(a,q.lane,q.division,q.swing,q.delay,q.origin)
        unique={}
        for r in sorted(rows,key=lambda x:abs(x.delta)):
            unique.setdefault((r.bar,r.beat),r)
        values=np.array([r.delta for r in unique.values()])
        med=float(np.median(values))
        spread=float(np.median(abs(values-med)))
        return ReviewResult(evidence=f"{len(unique)} vị trí · lệch trung vị {med:+.2f} ms · độ phân tán MAD {spread:.2f} ms · {len(rows)-len(unique)} nốt trùng vị trí."+timing_trend(list(unique.values())),
            findings=rhythm_readings(list(unique.values())),
            hits=[StrikeReading(**asdict(r)) for r in rows],listen=guide.listen,criteria=guide.criteria,
            metric=metric(q.kind,f"Lane {q.lane} · chia {q.division} · swing {q.swing*100:g}% · trễ {q.delay:g} ms · từ {q.origin:g} s",
                          [q.lane,q.division,q.swing,q.delay,q.origin,
                           sorted((r.bar,r.beat,round(r.goal,6)) for r in unique.values())],
                          float(np.median(abs(values))),len(unique),len(unique),len(rows)-len(unique)),
            limitation="Dương là muộn, âm là sớm. Mỗi vị trí tính nốt gần nhất. Không có mẫu đích nên chưa biết nốt thiếu. MIDI không cho biết âm sắc. Dùng tempo MIDI, mặc định 120 BPM nếu thiếu.",
            action="Nghe nốt so với click. Trong Piano Roll trên bản sao, thử dịch riêng nốt lệch rồi hoàn tác. Giữ nhấn nhá có chủ ý.")
    if q.kind=="voicing":
        events=voicings(a)
        if not events:
            raise ValueError("Thiếu nốt.")
        labels=[]
        last=set()
        previous_top=None
        for t,chord in events:
            shared=sorted(set(chord)&last)
            labels.append(f"{t:.3f} s · MIDI {', '.join(map(str,chord))} · rộng {max(chord)-min(chord)} bán cung · giữ chung {shared or '—'}")
            possible=chord_choices(chord)
            if possible:
                labels[-1]+=" · có thể là "+" hoặc ".join(possible)+degree(chord,q.key)
            if previous_top is not None:
                labels[-1]+=f" · nốt cao nhất {max(chord)-previous_top:+d} bán cung"
            previous_top=max(chord)
            last=set(chord)
        spans=[max(c)-min(c) for _,c in events if len(c)>1]
        return ReviewResult(findings=harmony_readings(events),
                            metric=metric(q.kind,"Tổng các kênh · tính pedal"+(" · "+q.key if q.key else ""),
                            ([q.key] if q.key else [])+[round(t,6) for t,_ in events],float(np.median(spans)),len(spans),len(events))
                            if spans else None,evidence=f"{len(events)} mốc vào nốt, gồm âm đang ngân theo pedal.",chords=labels,
            limitation=("Chỉ đối chiếu theo giọng bạn chọn. Bậc và hợp âm mượn là cách đọc có thể thử, chưa xác nhận chức năng."
                        if q.key else "Chưa chọn giọng nên chỉ đối chiếu tập nốt.")+
                       " Gộp các kênh. Nốt ngoài hợp âm, bè trống hoặc thiếu bass có thể làm tên hợp âm mơ hồ.",
            action="Trong Piano Roll, sao chép đoạn, giữ nốt chung và thử chuyển riêng bè trên một quãng tám rồi hoàn tác.",listen=guide.listen,criteria=guide.criteria)
    if q.kind=="arrangement":
        change=contrast(a,q.origin,q.hook,q.length)
        x,y=[analyze(a,start=t,duration=q.length) for t in (q.origin,q.hook)]
        duration=min(q.length,6.)
        clips=previews([x,y],0,duration,False)
        for clip,name in zip(clips,["Verse","Hook"]):
            clip.name=name
        return ReviewResult(evidence=f"Hook trừ verse · mức RMS {change['delta_db']:+.2f} dB · nửa tổng chênh lệch tuyệt đối tỷ trọng phổ {change['spectrum_change']:.2f} điểm %.",
            clips=clips,window=[0,duration],listen=guide.listen,criteria=guide.criteria,
            metric=metric(q.kind,f"Verse {q.origin:g} s · hook {q.hook:g} s · dài {q.length:g} s",
                          [q.origin,q.hook,q.length],change["delta_db"],2,2),
            limitation=f"Verse từ {q.origin:g} s và hook từ {q.hook:g} s, mỗi vùng {q.length:g} s. Thanh nghe tính từ đầu mỗi vùng. Phổ không xác nhận nhạc cụ hay độ hấp dẫn.",
            action="Nghe cân mức rồi thử bớt một lớp trước hook hoặc đổi quãng của bè đáp. So từng phương án với bản đầu.")
    if not b or not q.aligned:
        raise ValueError("Xác nhận hai stem cùng mốc.")
    info,other=inspect_audio(a),inspect_audio(b)
    if info.rate!=other.rate or info.frames!=other.frames or info.channels!=other.channels:
        raise ValueError("Xuất hai stem cùng thời lượng, số kênh và sample rate.")
    x,y=[analyze(raw,start=q.origin,duration=q.length) for raw in (a,b)]
    if min(x.rms,y.rms)<.001:
        raise ValueError("Stem quá nhỏ hoặc im lặng.")
    names=("Kick","Bass") if q.kind=="lowend" else ("Lead","Backing")
    checks=timed_checks([summarize(names[0],x),summarize(names[1],y)],max_band_hz=250 if q.kind=="lowend" else None)
    start=checks[0].start if checks else 0.
    stop=min(q.length,start+3,checks[0].end if checks else q.length)
    mix=replace(x,samples=x.samples+y.samples)
    clips=previews([x,y,mix],start,stop,False)
    for clip,name in zip(clips,(*names,"Ghép"),strict=True):
        clip.name=name
    return ReviewResult(evidence=(f"Cả hai cùng có ít nhất 20% năng lượng trong dải {checks[0].band} ở các ô 0,25 s này." if checks else "Không tìm thấy ô đủ ngưỡng chồng dải trong vùng đã chọn."),
        clips=clips,window=[q.origin+start,q.origin+stop],listen=guide.listen,criteria=guide.criteria,
        metric=metric(q.kind,f"Từ {q.origin:g} s · dài {q.length:g} s · {info.rate} Hz",
                      [q.origin,q.length,info.rate,info.channels],
                      checks[0].end-checks[0].start if checks else 0.,int(q.length*4),int(q.length*4)),
        limitation="Căn theo điểm xuất bạn xác nhận. Chồng phổ chưa chứng minh che lấp hoặc độ rõ lời.",
        action="Solo từng Insert rồi bật cùng nhau. Thử rút ngắn một đuôi âm trên bản sao, sau đó hoàn tác.")
