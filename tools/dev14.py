"""Versioned development cases, excluded from the runtime."""
from __future__ import annotations

# Each row is two commands with independently specified postconditions.
PAIRS = """93|Tăng thêm 5 BPM|83|Giảm đi 5 BPM
81|Ha tempo 7 BPM|95|Tang tempo 7 BPM
91|Bạn tăng giúp mình thêm 3 BPM nhé?|keep|Tăng thêm 3 BPM có ổn ko?
111|Đổi sang 111 BPM|keep|Đổi sang 111 BPM ổn k?
112|Chốt 112 BPM|keep|112 BPM chỉ là ví dụ
114|Đặt tempo 114 BPM|keep|Chưa chốt, đặt tempo 114 BPM
110|Lên 110 BPM|keep|Đang nghĩ đến việc lên 110 BPM
102|Tăng lên 102 BPM|keep|Tăng lên 102 BPM hông?
105|Doi sang 105 BPM|keep|Khoan doi sang 105 BPM
86|Bớt 2 BPM|90|Thêm 2 BPM
97|Đổi sang 97 BPM chứ không phải 98 BPM|98|Đổi sang 98 BPM chứ không phải 97 BPM
93|Tăng 5 BPM, giữ giọng|E|Giữ tempo, đổi giọng sang Mi thứ
104|Đừng đổi giọng, đặt tempo 104 BPM|keep|Đừng đổi tempo, giữ giọng
E|Đổi sang Mi thứ|keep|Bạn thấy thế nào về việc đổi sang Mi thứ?
F#|Chuyển sang Fa thăng thứ|F|Chuyển sang Fa thứ
Bb|Doi sang Si giang thu|B|Doi sang Si thu
C#|Đổi sang C♯ minor|C|Đổi sang C minor
G|Chuyển sang Sol thứ|keep|Chưa cần chuyển sang Sol thứ
A|Đổi sang La thứ|keep|Chỉ hỏi thôi, đổi sang La thứ được ko?
Eb|Chuyển qua Mi giáng thứ|E|Chuyển qua Mi thứ
bars8|Đổi thành 8 ô|bars2|Đổi thành 2 ô
bars5|Thêm 1 ô|bars3|Bớt 1 ô
bars6|Tăng thêm 2 ô|90|Tăng thêm 2 BPM
bars7|Đổi thành 7 bars|keep|Nếu đổi thành 7 bars thì sao?
p108|Nghe thử ở 108 BPM|108|Đặt tempo 108 BPM
p90|Thử nghe ở 90 BPM|keep|90 BPM có hợp không?
p115|Nghe tạm 115 BPM|115|Đổi sang 115 BPM
p94|Nghe thử 94 BPM đừng lưu|94|Chốt 94 BPM
p80|Phát thử 80 BPM|80|Hạ xuống 80 BPM
p84|Nghe thử giảm 4 BPM|84|Giảm 4 BPM
+-|Tăng độ dài nốt và giảm velocity|-+|Giảm độ dài nốt và tăng velocity
-+|Tăng velocity rồi rút ngắn nốt|+-|Giảm velocity rồi kéo dài nốt
0+|Tang velocity cua hi-hat|0-|Giam velocity cua hi-hat
0-|Giảm lực đánh nốt, không đổi tempo|0+|Tăng lực đánh nốt, không đổi tempo
+0|Kéo dài nốt trong Piano roll|-0|Rút ngắn nốt trong Piano roll
0-|Giảm velocity mà không tăng tốc độ bài|0+|Tăng velocity mà không giảm tốc độ bài
+0|Tang do dai not va dung doi velocity|-0|Giam do dai not va dung doi velocity
0-|Giảm velocity của kick nhưng đừng đổi swing|0+|Tăng velocity của kick nhưng đừng đổi swing
0-|Đừng tăng tempo, giảm velocity|0+|Đừng giảm tempo, tăng velocity
+-|Kéo dài nốt, hạ velocity|-+|Rút ngắn nốt, nâng velocity"""


def development() -> list[tuple[str,str]]:
    cases=[]
    for pair in PAIRS.splitlines():
        left,a,right,b=pair.split("|")
        cases.extend([(left,a),(right,b)])
    assert len(cases)==len(set(cases))==80
    return cases


def dialogues() -> list[list[tuple[str,str]]]:
    # Base D minor 88 BPM. Every conversation has at least three more turns.
    cases=[]
    for i, (key,word) in enumerate(zip(("E","F","C","G","A","B","Bb","F#","Eb","C#"),
             ("Mi","Fa","Đô","Sol","La","Si","Si giáng","Fa thăng","Mi giáng","Đô thăng"),strict=True)):
        n=91+i
        cases.extend([
            [(key,f"Đổi sang {word} thứ"),("keep",f"Nếu tăng lên {n} BPM thì sao?"),("undo","Hoàn tác")],
            [(str(n),f"Chốt {n} BPM"),("keep",f"Chưa chốt đổi sang {word} thứ"),("undo","Undo")],
            [("p"+str(n),f"Thử nghe {n} BPM"),("keep","Giữ bản hiện tại"),(key,f"Chuyển qua {word} thứ")],
            [(key,f"Đổi giọng sang {word} thứ"),(str(n),f"Tăng thêm {n-88} BPM"),("undo","Hoàn tác thay đổi")],
        ])
    return cases
