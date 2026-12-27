"""Additional internal task-family checks for the frozen 1b9e1cb candidate only."""
from pathlib import Path
import csv
import hashlib
import json
import os
from .eval13 import ask,cases,MODES
from coach import knowledge as kb
from coach.intent import fold

# Chapter and first-action cues from the permitted PC practice notes.
TASKS = (
    ("import","track","Lúc nhập tệp MIDI nhiều bè vào Piano roll, giữ lại đúng một track thế nào?"),
    ("step-burn","burn","Pattern từ Channel Rack đang tự lặp, em muốn trải phần đã lặp ra thành bước thật để sửa một lần."),
    ("vocode","bands","Tăng số dải phân tích của Vocoder trong FL có tác dụng gì?"),
    ("write-word-image","cảm xúc","Lời tả cảm xúc quá chung. Có bài tập thay bằng hình ảnh cụ thể trên cùng nhạc đệm không?"),
    ("write-song-cut","verse","Verse của em có hai câu kể cùng một việc. Kiểm xem bỏ bớt lời có tốt hơn thế nào?"),
    ("write-verse-gap","khoảng nghỉ","Đặt câu đáp của nhạc cụ ở đâu để phần đệm tránh chen vào chữ cuối?"),
    ("write-one-pitch","cùng cao độ","Em chỉ dùng một cao độ để học viết tiết tấu giai điệu được không?"),
    ("write-bridge-view","kể","Phần bridge muốn đổi góc kể trước điệp khúc cuối, em thử sao?"),
    ("style-atl-trio","1/3","Cách nghe ra khác biệt giữa chùm ba và chùm bốn hi-hat trong Atlanta trap?"),
    ("style-lofi","snap","Muốn hat kiểu lo-fi hơi sau nhịp. Có cách tự kéo trong Piano roll để nghe thử không?"),
    ("style-jersey","kick","Em muốn tập tiết tấu kick kiểu Jersey Club bằng step sequencer."),
    ("style-drill","snare","Trong drill, có thể thử đổi vị trí snare mà giữ nguyên kick để nghe nhịp nửa tốc độ thế nào?"),
    ("style-dnb","filter","Em muốn thử độ mở bộ lọc trên bass drum and bass, nên bắt đầu ra sao?"),
    ("style-techno","16","Trong techno, thay điểm nhấn để tạo chuyển động mà chỉ dùng một nốt lặp thế nào?"),
    ("style-pop-top","ngân","Luyện viết topline pop bằng cách ngân trên hai ô hợp âm thế nào?"),
    ("style-kpop-cut","áp chót","Muốn thêm nhát nhỏ trong câu lead K-pop mà không đổi tổng độ dài, nên thử chỗ nào?"),
)


def run() -> None:
    if not os.getenv("DAW_RUN") or os.getenv("GEMINI_API_KEY"):
        raise SystemExit("offline child only")
    assert not set(t[0] for t in TASKS).intersection(n for r in cases()[:130] for n in r[0].split(","))
    assert all("fl-"+key in {r["id"] for r in kb.catalog()} for key,_,_ in TASKS)
    out=Path(os.environ["DAW_RUN"])
    with (out/"transfer.csv").open("x",encoding="utf8",newline="") as file:
        w=csv.writer(file,lineterminator="\n")
        w.writerow(["task","mode","first","action_cue","has_check","ok"])
        kb.build(kb.DEFAULT)
        for m in MODES[1:]:
            os.environ.update(DAW_GRAPH12=m[0],DAW_AGENT12=m[1])
            score=0
            for key,cue,prompt in TASKS:
                result=ask(prompt)
                first=result.sources[0].id.split(":")[0] if result.sources else ""
                action=fold(cue) in fold(result.next_action)
                check=bool(result.verify and result.limitations)
                ok=first=="fl-"+key and action and check
                score+=ok
                w.writerow([key,m,first,action,check,ok])
            print(m,score,len(TASKS))


if __name__=="__main__":
    print(hashlib.sha256(json.dumps(TASKS,ensure_ascii=False).encode()).hexdigest())
    run()
