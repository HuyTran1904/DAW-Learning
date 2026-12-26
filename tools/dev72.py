"""Open author controls, separate from both training and sealed evaluation."""
from collections.abc import Iterator
from .dev65 import STARTS


def chains() -> Iterator[tuple[str,list[tuple[str,dict,str]]]]:
    for k,name,t,n,key,new,style in STARTS[:3]:
        s=dict(key=k,style=style,bars=n,tempo=t,mode="minor",easy=False)
        a=dict(s,key=key)
        b=dict(s,tempo=t+4)
        h=dict(s,bars=n+1)
        first=(f"Viết vòng hợp âm {style} {n} ô {name} {t} BPM",s,"create")
        again=("Vẫn giữ cái trước",s,"keep")
        undo=("Hoàn tác phần vừa sửa",s,"undo")
        why=("Vì sao?",s,"explain")
        play=("Nghe thử",s,"play")
        up=("Tăng 4 BPM",b,"edit")
        change=(f"Chuyển sang {new}",a,"edit")
        for i,steps in enumerate([
           [("Bạn đừng tăng lên 128 BPM nha",s,"deny"),again],
           [(f"Anh đừng chuyển sang {new} nhé",s,"deny"),why],
           [("Làm ơn đừng giảm 5 BPM",s,"deny"),play],
           [("Bạn đừng phát thử",s,"deny"),up],
           [(f"Không đổi giọng, chuyển sang {new}",s,"ask"),change,undo],
           [("Tăng 6 BPM rồi giảm 2 BPM giùm mình",b,"edit"),undo],
           [(f"Hạ xuống {t-4} BPM và phát lại",dict(s,tempo=t-4),"play"),undo],
           [(f"Đổi từ {t} lên {t+4}",b,"edit"),("Dừng phát",b,"stop")],
           [(f"Đừng đổi từ {t} lên 146 BPM, chỉ phát lại",s,"play"),again],
           [(f"Giữ {t} BPM, đừng tăng. Chuyển sang Trap giúp mình",dict(s,style="Trap"),"edit"),("Vì sao?",dict(s,style="Trap"),"explain")],
           [(f"Cho mình thử ở {t+5} BPM nhưng đừng lưu",s,"preview"),play],
           [("Bạn tăng giúp mình 4 BPM được không?",b,"edit"),undo],
           [("Thầy bảo đừng tăng tốc, vậy tại sao?",s,"explain"),why],
           [('Bạn An nói “tăng 8 BPM”, ý là sao?',s,"explain"),up],
           [('Câu "chuyển sang Mi thứ" nghĩa là gì?',s,"explain"),again],
           [("Nếu tay trống tăng 8 BPM thì sao?",s,"explain"),why],
           [("Không phải 102 BPM, ý mình là "+str(t+4)+" BPM",b,"edit"),undo],
           [("Em ơi đừng đổi giọng",s,"deny"),change],
           [("Bạn đừng dùng piano để tăng 5 BPM",s,"deny"),why],
           [("Khoan phát lại nha",s,"deny"),play],
           [("giu nguyen giong, tang 4 bpm",b,"edit"),undo],
           [("Play lại",s,"play"),("Stop",s,"stop")],
           [("Đổi sang 6/8",s,"ask"),again],
           [("Đổi từ 301 lên 302",s,"ask"),up],
           [("Giữ tempo và tăng lên 140 BPM",s,"ask"),again],
           [("Đừng tăng 3 BPM, chỉ thêm 1 ô",h,"edit"),undo],
           [(f"Từ {n} ô qua {n+1} ô",h,"edit"),("Đừng phát thử",h,"deny")],
           [("Hạ 99 BPM rồi phát lại",s,"ask"),why],
           [change,("Vẫn giữ cái trước",a,"keep"),undo],
           [up,("Hoàn tác phần vừa sửa",s,"undo"),("Hoàn tác",s,"ask")],
           [("Nghe cách phối 2",s,"play"),("Cho nghe riêng",s,"solo")],
           [("Cho nghe riêng",s,"ask"),play],
           [("Bật mí lý do xếp vòng này với",s,"explain"),up],
           [("Kể mình nghe vì sao chọn vòng này",s,"explain"),why],
           [("Cho mình nghe lại vòng này với",s,"play"),again],
           [("Bật lại loop này dùm mình",s,"play"),why],
           [("Đừng nghe thử, đừng đổi giọng",s,"deny"),again],
           [("Em muốn tăng 4 bpm",b,"edit"),("Đừng hạ xuống 80 BPM",b,"deny")],
           [(f"Chuyển từ {name} qua {new} và tăng 4 BPM",dict(a,tempo=t+4),"edit"),undo],
           [("Giảm 2 BPM rồi tăng 6 BPM",b,"edit"),("Giảm 4 BPM",s,"edit"),play],
        ],1):
            yield f"family{i:02}",[first,*steps]
