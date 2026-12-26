"""A constrained eight-bar exercise. No instrument detection or aesthetic grading."""
from io import BytesIO
from struct import error as StructError
import mido
import numpy as np
from .audio import analyze,inspect_audio
from .practice_score import Note,Score


def offsets(raw:bytes)->list[float]:
    if not raw.startswith(b"MThd"):
        raise ValueError("Không đọc được MIDI. Kiểm tra định dạng rồi xuất lại.")
    if len(raw)>512*1024:
        raise ValueError("MIDI tối đa 512 KiB")
    try:
        file=mido.MidiFile(file=BytesIO(raw))
    except (EOFError, OSError, ValueError, TypeError, LookupError, OverflowError, StructError) as exc:
        raise ValueError("MIDI hỏng") from exc
    ppq=file.ticks_per_beat
    if ppq<=0 or file.type not in (0,1):
        raise ValueError("Cần MIDI dùng PPQ, loại 0 hoặc 1")
    ticks=[]
    explicit=False
    for track in file.tracks:
        t=0
        for msg in track:
            t+=msg.time
            if t>32*ppq:
                raise ValueError("Đoạn dài hơn tám ô")
            if msg.type=="set_tempo":
                if msg.tempo!=500000:
                    raise ValueError("Cần tempo cố định 120 BPM")
                explicit |= t==0
            if msg.type=="time_signature" and (msg.numerator,msg.denominator)!=(4,4):
                raise ValueError("Cần nhịp 4/4")
            if msg.type=="note_on" and msg.velocity and msg.note==39 and msg.channel==9:
                ticks.append(t)
    if not explicit or len(ticks)!=16:
        raise ValueError("Cần tempo từ đầu và 16 clap nốt 39 trên kênh 10")
    result=[round((t-(1+i*2)*ppq)*500/ppq,5) for i,t in enumerate(sorted(ticks))]
    if any(abs(v)>=250 for v in result):
        raise ValueError("Kiểm tra mốc đầu và phách 2, 4 của từng ô")
    return result


def change(a:list[float],b:list[float],target:int)->tuple[int,float]:
    """Same note in both takes. Never compare the two independently selected maxima."""
    i=max(range(16),key=lambda k:abs(a[k]-target))
    return i,round(abs(a[i]-target)-abs(b[i]-target),5)


def render(values:list[float],bar:int)->Score:
    notes=[Note(i*480,80,36,68 if i else 100,9) for i in range(4)]
    for i in range(2):
        notes.append(Note((2*i+1)*480+round(values[bar*2+i]*.96),110,39,90,9))
    return Score(120,1,tuple(notes),(str(bar+1),))


def technical(data:bytes)->str:
    info=inspect_audio(data)
    if not data.startswith(b"RIFF") or info.seconds>32:
        raise ValueError("Chọn WAV tối đa 32 giây")
    report=analyze(data)
    peak=report.peak
    if not peak:
        return "WAV im lặng. Kiểm tra nút tắt tiếng trên Mixer, xuất lại rồi nghe từ đầu."
    first=int(np.flatnonzero(np.max(abs(report.samples),axis=1)>=peak*.01)[0])
    rails=int(np.count_nonzero(abs(report.samples)>=.9999))
    return (f"WAV {report.rate} Hz · đỉnh {peak:.4f}, {rails} mẫu |x| ≥ 0,9999. "
            f"Mốc đầu đạt 1% đỉnh ở {first/report.rate:.4f} s. "
            "Nhiễu có thể làm mốc sớm. Đỉnh cao chưa đủ kết luận méo hoặc clap bị trễ. "
            "Nghe lại đầu bản xuất và kiểm tra Mixer. Dùng MIDI để so riêng clap.")
