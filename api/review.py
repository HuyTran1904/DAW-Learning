"""File-only submission endpoint. Never accepts paths or model results."""
from dataclasses import asdict, replace
from typing import Literal

import numpy as np
from pydantic import Field

from coach.audio import analyze,inspect_audio,MAX_UPLOAD_BYTES
from coach.genre_checks import listening_checks
from coach.stems import summarize,timed_checks
from coach.studio_review import grid,contrast,voicings
from .classroom import Model
from .mix_coach import CoachClip,previews


class Submission(Model):
    kind: Literal["groove","voicing","lowend","vocal","arrangement"]
    genre: str=Field(default="",max_length=60)
    lane: int=Field(default=36,ge=0,le=127)
    division: int=Field(default=2,ge=1,le=4)
    swing: float=Field(default=0,ge=0,le=.75)
    delay: float=Field(default=0,ge=-250,le=250)
    origin: float=Field(default=0,ge=0,le=900)
    hook: float=Field(default=4,ge=0,le=900)
    length: float=Field(default=4,ge=.5,le=30)
    aligned: bool=False


class StrikeReading(Model):
    bar:int
    beat:float
    time:float
    goal:float
    delta:float
    velocity:int
    duration:float
    lane:int


class ReviewResult(Model):
    evidence:str
    limitation:str
    action:str
    listen:str
    hits:list[StrikeReading]=[]
    clips:list[CoachClip]=[]
    window:list[float]=[]
    chords:list[str]=[]


def review(q: Submission, a: bytes, b: bytes=b"") -> ReviewResult:
    if not a or max(len(a),len(b))>MAX_UPLOAD_BYTES:
        raise ValueError("Kích thước không hợp lệ.")
    prompts=list(listening_checks("pocket" if q.kind=="groove" else q.kind,[q.genre]).values())
    listen=" ".join(prompts[:2]) or "Nghe lại bản gốc rồi bản thử. Bạn muốn giữ thay đổi nào?"
    if q.kind in {"voicing","groove"} and len(a)>512*1024:
        raise ValueError("MIDI tối đa 512 KiB.")
    if q.kind=="groove":
        rows=grid(a,q.lane,q.division,q.swing,q.delay,q.origin)
        unique={}
        for r in sorted(rows,key=lambda x:abs(x.delta)):
            unique.setdefault((r.bar,r.beat),r)
        values=np.array([r.delta for r in unique.values()])
        med=float(np.median(values))
        spread=float(np.median(abs(values-med)))
        return ReviewResult(evidence=f"{len(unique)} vị trí · lệch trung vị {med:+.2f} ms · độ phân tán MAD {spread:.2f} ms · {len(rows)-len(unique)} nốt trùng vị trí.",
            hits=[StrikeReading(**asdict(r)) for r in rows],listen=listen,
            limitation="Dương là muộn, âm là sớm. Mỗi vị trí tính nốt gần nhất. Không có mẫu đích nên chưa biết nốt thiếu. MIDI không cho biết âm sắc. Dùng tempo MIDI, mặc định 120 BPM nếu thiếu.",
            action="Nghe nốt so với click. Trong Piano Roll trên bản sao, thử dịch riêng nốt lệch rồi hoàn tác. Giữ nhấn nhá có chủ ý.")
    if q.kind=="voicing":
        events=voicings(a)
        if not events:
            raise ValueError("Thiếu nốt.")
        labels=[]
        last=set()
        for t,chord in events:
            shared=sorted(set(chord)&last)
            labels.append(f"{t:.3f} s · MIDI {', '.join(map(str,chord))} · rộng {max(chord)-min(chord)} bán cung · giữ chung {shared or '—'}")
            last=set(chord)
        return ReviewResult(evidence=f"{len(events)} mốc vào nốt, gồm âm đang ngân theo pedal.",chords=labels,
            limitation="Gộp các kênh. Nốt ngoài hợp âm, bè trống hoặc thiếu bass có thể làm tên hợp âm mơ hồ.",
            action="Trong Piano Roll, sao chép đoạn, giữ nốt chung và thử chuyển riêng bè trên một quãng tám rồi hoàn tác.",listen=listen)
    if q.kind=="arrangement":
        change=contrast(a,q.origin,q.hook,q.length)
        x,y=[analyze(a,start=t,duration=q.length) for t in (q.origin,q.hook)]
        duration=min(q.length,6.)
        clips=previews([x,y],0,duration,False)
        for clip,name in zip(clips,["Verse","Hook"]):
            clip.name=name
        return ReviewResult(evidence=f"Hook trừ verse · mức RMS {change['delta_db']:+.2f} dB · nửa tổng chênh lệch tuyệt đối tỷ trọng phổ {change['spectrum_change']:.2f} điểm %.",
            clips=clips,window=[0,duration],listen=listen,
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
        clips=clips,window=[q.origin+start,q.origin+stop],listen=listen,
        limitation="Căn theo điểm xuất bạn xác nhận. Chồng phổ chưa chứng minh che lấp hoặc độ rõ lời.",
        action="Solo từng Insert rồi bật cùng nhau. Thử rút ngắn một đuôi âm trên bản sao, sau đó hoàn tác.")
