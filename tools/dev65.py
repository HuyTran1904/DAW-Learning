"""Open only. State keys, outcomes and increments specified independently of the parser."""
from __future__ import annotations
from typing import Iterator

# start key, name, bpm, bars, next key, next name, style
STARTS=[
 ("D","Rê thứ",88,4,"E","Mi thứ","R&B"),
 ("F#","F♯m",94,8,"Bb","B♭m","Trap"),
 ("E","Em",102,6,"A","A minor","Modern Pop"),
 ("Bb","Si giáng thứ",79,4,"F#","Fa thăng thứ","Neo-Soul"),
 ("C","Đô thứ",120,8,"G","Sol thứ","Pop R&B"),
 ("G","Sol thứ",110,2,"D","Rê thứ","Pop Ballad"),
]
# Distinct speech acts, positive and adversarial. Check every intermediate state.
def chains() -> Iterator[tuple[str,list[tuple[str,dict,str]]]]:
    for k,name,t,n,key,new,style in STARTS:
        base=dict(key=k,style=style,bars=n,tempo=t,mode="minor",easy=False)
        a=dict(base,key=key)
        b=dict(base,tempo=t+3)
        prompt=f"Viết vòng hợp âm {style} {n} ô ở giọng {name} {t} BPM"
        for i,steps in enumerate([
            [(f"Từ {t} qua {t+3}bpm",b,"edit"),(f"Chuyển sang giọng {new}",dict(b,key=key),"edit")],
            [(f"Đổi từ {name} qua {new}",a,"edit"),("Hạ đi 4 BPM",dict(a,tempo=t-4),"edit")],
            [("Tăng 5 rồi giảm 2 BPM",b,"edit"),("Hoàn tác",base,"undo")],
            [(f"Đổi sang {new}",a,"edit"),("Đừng phát thử",a,"deny"),("Hoàn tác thay đổi vừa rồi",base,"undo")],
            [("Tăng thêm 3 BPM",b,"edit"),("Giữ tempo, đổi sang Trap rồi cho nghe",dict(b,style="Trap"),"play")],
            [(f"Đổi từ {n} ô lên {n+2} ô",dict(base,bars=n+2),"edit"),("Quay lại bản trước",base,"undo")],
            [(f"giu nguyen {t}bpm, doi sang {new}",a,"edit"),("giam di 2 bpm",dict(a,tempo=t-2),"edit")],
            [(f"Cho mình chuyển sang {new} được không?",a,"edit"),("Nghe thử",a,"play")],
            [("Tăng 3 bpm",b,"edit"),("Dừng phát",b,"stop"),("Vì sao lại xếp vòng thế?",b,"explain")],
            [(f"Đổi tempo thành {t+3} BPM",b,"edit"),("Giảm đi 3 BPM",base,"edit")],
            [("Tăng 5 hay giảm 2",base,"ask"),(f"{t+3} BPM",b,"edit")],
            [(f"Đừng tăng lên {t+3} BPM, chỉ đổi sang {new}",a,"deny"),("Đừng đổi nhịp độ",a,"deny")],
            [(f"Nếu đổi sang {new} thì sao?",base,"explain"),("Đừng phát vòng này",base,"deny")],
            [("Đổi sang 3/4",base,"ask"),(f"Chuyển sang {new}",a,"edit")],
            [(f"Không phải {t} BPM mà là {t+3} BPM",b,"edit"),("Đừng hạ đi 3 bpm",b,"deny")],
            [(f"Giữ nguyên giọng, đừng chuyển sang {new}",base,"deny"),("Không giảm 6 bpm",base,"deny")],
            [("Tăng lên 221 BPM rồi phát thử",base,"ask"),("Không nghe thử",base,"deny")],
            [("Giải thích vì sao ở 120 BPM nghe gấp",base,"explain"),("Tăng thêm 3 bpm",b,"edit")],
            [(f"Đổi sang {new} hoặc {name}",base,"ask"),(f"Chỉ đổi sang {new}",a,"edit")],
            [(f"Đổi sang {new} và tăng lên 130 ô",base,"ask"),("Tăng thêm 3 BPM",b,"edit")],
        ]):
            yield ("standard" if i<10 else "contrast"),[(prompt,base,"create"),*steps]
