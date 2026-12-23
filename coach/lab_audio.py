"""Deterministic two- or four-bar 4/4 listening studies composed for this app."""
from .practice_score import Note, Score

# Label, tempo, length, and the one intended difference between the two versions.
STUDIES = {
    "nine": ("Dm7 và Dm9", 88, 2, "A có D F A C. B thêm E phía trên, nghe nốt cao nhất."),
    "hat": ("Trọng âm hi-hat", 88, 2, "B giảm lực các tiếng hat chẵn. Bass và kick giữ nguyên."),
    "tune": ("So nốt bass với D", 144, 2, "A cùng tên nốt D, B nâng bass một bán âm. Đây là âm tổng hợp, không đo sample 808."),
    "pocket": ("Vị trí bass", 90, 2, "B vào muộn 25 ms ở bè bass. Kick và hat đứng yên."),
    "answer": ("Hỏi và đáp", 96, 2, "B dời ba nốt đáp ra sau câu dẫn."),
    "near": ("Bè gần", 80, 2, "B giữ C E G tại chỗ khi Cmaj7 chuyển sang Am7."),
    "push": ("Đón phách", 100, 2, "B vào hợp âm thứ hai sớm nửa phách, trống không dịch."),
    "hook": ("Đuôi hook", 120, 2, "B đổi nốt cuối câu thứ hai từ A thành B."),
    "lift": ("Thêm lớp", 120, 4, "B thêm bè cao ở hai ô cuối, giữ motif."),
    "tail": ("Đuôi bass", 150, 2, "B ngắt bass trước kick thứ hai của mỗi ô."),
    "roll": ("Hat chia ba", 144, 2, "B chia phách cuối thành ba tiếng hat thay vì hai."),
    "breath": ("Chỗ thở", 72, 2, "B ngắt sớm nốt cuối ô đầu để tạo một khoảng nghỉ."),
    "swell": ("Cường độ", 75, 4, "B tăng lực qua bốn ô. Cả đoạn được cân RMS, từng ô giữ tương phản."),
}


def example(pair: str, variant: bool) -> Score:
    _,bpm,bars,_ = STUDIES[pair]
    notes: list[Note]=[]
    labels=[]
    for bar in range(bars):
        start=bar*1920
        def place(tick: int,pitch: int,length: int=360,vel: int=80,ch: int=0) -> None:
            notes.append(Note(start+tick,length,pitch,vel,ch))
        def chord(tick: int,keys: tuple[int,...],velocity: int=75) -> None:
            for pitch in keys:
                place(tick,pitch,720,velocity)
        labels.append("Ô "+str(bar+1))
        if pair=="nine":
            chord(0,(50,53,57,60,64) if variant else (50,53,57,60))
            labels[-1]="Dm9" if variant else "Dm7"
        elif pair=="tune":
            place(0,50,1500,72,1)
            place(0,38+int(variant),1500)
        elif pair=="hat":
            for pos in (0,960):
                place(pos,36,220,114,9)
                place(pos,38+bar,560,92)
            for i in range(8):
                place(i*240,42,100,42 if variant and i%2 else 89,9)
        elif pair=="pocket":
            for pos in (0,960):
                place(pos,36,220,114,9)
                place(pos+int(variant)*18,38+bar,560,92)
            for i in range(8):
                place(i*240,42,100,62 if i%2 else 89,9)
        elif pair=="answer":
            for i,pitch in enumerate((62,65,69)):
                place(240*i,pitch,218)
                place(240*i+(960 if variant else 240),pitch+12,160,68,1)
        elif pair=="near":
            keys=(60,64,67,71) if not bar else ((57,60,64,67) if variant else (57,72,76,79))
            labels[-1]=("Cmaj7","Am7")[bar]
            for tick in (0,960):
                chord(tick,keys)
        elif pair=="push":
            for i in range(4):
                place(i*480,36,180,88,9)
            chord(-240 if variant and bar else 0,(60,64,67) if not bar else (57,60,64))
        elif pair in {"hook","lift"}:
            for i,pitch in enumerate((64,67,69)):
                altered=pair=="hook" and bar==1 and i==2 and variant
                place(i*480,pitch+2*int(altered))
                if pair=="lift" and variant and bar>=2:
                    place(i*480,pitch+12,310,54,1)
        elif pair=="tail":
            for pos in (0,480):
                place(pos,36,220,112,9)
            place(0,33,380 if variant else 880,90)
        elif pair=="roll":
            place(0,36,220,112,9)
            place(960,39,190,100,9)
            for tick in (*range(0,1440,240),*range(1440,1920,160 if variant else 240)):
                place(tick,42,92,96,9)
        elif pair=="breath":
            for i,pitch in enumerate((60,64,67,64)):
                place(i*480,pitch,120 if variant and not bar and i==3 else 464)
        elif pair=="swell":
            chord(0,(48,64,67),[42,62,83,106][bar] if variant else 78)
    return Score(bpm,bars,tuple(sorted(notes,key=lambda n:n.tick)),tuple(labels))
