"""PC15 internal transfer tasks only, never imported by the runtime."""
from __future__ import annotations
from hashlib import sha256
import json
from pathlib import Path
import random

SEED=150028
FL="""piano|f7|Muốn mở Piano roll thì em làm sao?
piano|f7|Mở Piano roll của nhạc cụ vừa chọn ở đâu?
edit|ctrl+d|Đang trong Piano roll lỡ Ctrl+A hết rồi, bỏ chọn nốt thế nào?
edit|ctrl+d|Lo Ctrl A trong piano roll, huy chon nhung con not
midi|enable|Bấm chuột trên phím ảo có tiếng, sao phím đàn ngoài im vậy anh?
midi|enable|Controller im nhưng click chuột nghe được
score-log|score log|Em lỡ quên bật ghi, tìm nốt MIDI đã chơi ở đâu
score-log|score log|MIDI vua dan chua luu lay lai duoc khong
record|record|Muốn bắt đầu ghi nốt MIDI vào pattern rỗng
record|record|Ghi MIDI từ giờ thì bật phần nào?
pattern|ctrl+x|Tách riêng hi hat chung kênh clap để đem qua pattern mới
pattern|ctrl+x|Mình chuyển hat, để clap trong Pattern cũ bằng cách nào?
ghost|alt+v|Em muốn thấy nốt mờ từ nhạc cụ khác trong Piano roll
ghost|alt+v|Bật Ghost channels chỗ nào khi so bè
velocity|velocity|Tăng dần lực đánh kick ở cuối câu
velocity|velocity|Ha velocity snare cho deu
edit|trai|Rút ngắn nốt cuối trong piano roll, giữ lực đánh
edit|phai|Kéo dài nốt trong Piano roll mà giữ velocity
zip|save as|Làm thế nào lưu project MIDI trong bản Trial?
zip|save as|Mấy nốt mới ghi, em cần lưu cả dự án flp
phaser|stages|Chức năng Stages trên Fruity Phaser là sao
chorus|depth|Fruity Chorus điều khiển Depth nằm đâu?
quantizer|sensitivity|Chỉ muốn căn nốt quanh lưới, giải thích Sensitivity của Quantizer
swing-mix|swingmix|Set swingmix trên channel được chọn để làm gì?
sampler|mau|hi hat chói quá mà không dùng EQ, nên nghe thử gì
balance|gain|hi hat nhỏ quá, giúp em thử trước khi sửa mẫu
stamp|stamp|Ở Piano roll dùng Stamp để đặt hợp âm ra sao?
flam|flam|Công cụ Flam dùng ở Piano roll thế nào?
articulate|articulate|Làm sao dùng Articulate nối nốt ở Piano roll
strum|strum|Chỉ mình công cụ Strum khi viết hợp âm guitar
flip|flip|Hướng dẫn Flip trong piano roll khi muốn đảo câu
chopper|chop|Dùng Chopper để chia một nốt giữ dài?
crossfade|fade|Làm crossfade giữa hai audio clip trong playlist
meter|time signature|Trong project đổi time signature ngay giữa bài ở đâu
ppq|ppq|Đặt PPQ của project ở chỗ nào vậy
polarity|polarity|Trong Mixer em muốn thử đảo cực bằng invert polarity
glue|glue|Gộp hai nốt nối nhau bằng Glue ở đâu
swap|swap|Muốn thử Swap stereo channels trong Mixer
pan|pan|Pan một insert trên mixer qua trái thế nào
knee|knee|Nút Knee khi nén với Fruity Limiter ảnh hưởng gì"""

DRUMS="""Đẩy lực đánh {x} lên, hạ velocity {y}
Nâng velocity {x} nhưng {y} velocity thấp hơn
Nhờ bạn tăng velocity kênh {x} và hạ lực đánh {y}
Tăng dần velocity {x}, giảm velocity {y}
Tăng velocity {x} còn giảm {y}
Tăng lực đánh {x}, giảm lực đánh {y}, đừng đổi tempo
Increase {x} velocity, decrease {y} velocity
{y} velocity thấp hơn và {x} velocity cao hơn
Giảm velocity {y} rồi nâng lực đánh {x}
Ha vel {y}, tang vel {x}, giu toc do"""

DIALOGUE="""keep|Đổi sang La thứ chỉ là ý tưởng
keep|Tăng tempo 4 BPM thì bạn nghĩ sao?
keep|Em đang nghĩ đến việc chuyển sang Son trưởng
keep|Chưa chốt tăng lên 119 BPM
keep|Sang Fa thứ chỉ là phương án thôi
keep|Ví dụ đổi giọng sang Mi thứ
keep|Giữ như cũ, chưa muốn đổi sang Đô trưởng
keep|Đổi thành 6 ô để tham khảo thôi
keep|Khoan đã, đừng tăng lên 123 BPM
keep|Đổi sang La thứ hợp không?
undo|Đổi sang Mi thứ
undo|Chuyển sang Sol trưởng
undo|Đổi sang Đô thứ giúp mình
undo|Giữ nguyên tempo và đổi sang Fa thứ
undo|Chuyển sang La thứ nhé
undo|Tăng thêm 7 BPM
undo|Giảm đi 6 BPM
undo|Cho mình 8 ô
undo|Đổi thành 92 BPM
undo|Chuyển sang Si giáng thứ
preview|Nghe thử 104 BPM
preview|Cho nghe thử giọng Mi thứ
preview|Nghe thử khi tăng thêm 3 BPM
preview|Thử nghe ở giọng Sol trưởng
preview|Nghe thử 8 ô thôi
preview|Nghe tạm khi đổi sang Fa thứ
preview|Nghe thử giảm 4 BPM
preview|Nghe thử khi chuyển qua La thứ
preview|Cho mình nghe thử Đô trưởng
preview|Nghe thử cùng vòng ở 102 BPM
topic|Chuyển sang La thứ
topic|Đổi sang Rê trưởng
topic|Giữ 88 BPM, chuyển sang Fa trưởng
topic|Giúp mình tăng thêm 2 BPM
topic|Hạ tempo xuống 80 BPM
topic|Đổi thành 8 ô
topic|Doi sang Mi thu
topic|Chuyển về Đô trưởng
topic|Tăng lên 103 BPM
topic|Chuyển sang Si thứ"""

MISSING="""Máy mình chưa có Fruity Limiter mà muốn bass nhường kick, nén sao
Không hỗ trợ Fruity Limiter, nén bass theo kick thế nào
Không được dùng Limiter, làm sao dùng sidechain cho kick và bass?
Nén bass theo kick, không có plugin Fruity Limiter
Bên mình chưa cài Limiter, kick cần kích nén bass
Không dùng Fruity Limiter thì xử lý sidechain thế nào
Bass 808 và kick đè nhau, tránh Fruity Limiter
Kick muốn duck bass, máy không cài Limiter
Nén bass theo kick nhưng máy em không có Limiter
Ép bass lùi theo kick nhưng không dùng plugin Fruity Limiter
Em chưa có file, đo RMS bao nhiêu dB?
Mình chưa nộp WAV, peak chính xác là bao nhiêu?
Đo giúp em LUFS bài này đi
Bản này của mình bị clipping chỗ nào, cho số đo
Peak bài mình chính xác bao nhiêu dBFS?
Bản mix của em có bao nhiêu giây im lặng?
Tính RMS từ nốt MIDI
MIDI cho biết LUFS của giọng hát được không?
Đọc tick từ WAV để xem timing kick
Chỉ có WAV, đọc velocity của nốt bass
Giữ velocity kick, không chỉnh lực
Giữ nguyên tempo, khoan đổi tốc độ
Giữ nguyên nốt, không tăng velocity
Mình muốn giữ chiều dài nốt, đừng rút ngắn nốt
Không tăng velocity snare, giữ như cũ
Giữ lực đánh hi-hat, không chỉnh velocity
Mình chưa muốn đổi giọng, giữ nguyên giọng
Giữ nguyên tempo hôm qua, chưa muốn đổi
Giữ velocity và giữ độ dài nốt trong Piano roll
Đừng giảm lực đánh snare, chỉ giữ velocity"""


def rows() -> list[list]:
    data=[["fl",*x.split("|")] for x in FL.splitlines()]
    for pattern in DRUMS.splitlines():
        for a,b in [("kick","clap"),("clap","hi-hat"),("snare","clap"),("hi-hat","kick"),("snare","hi-hat")]:
            data.append(["multi",a,b,pattern.format(x=a,y=b)])
    data.extend(["dialogue",*x.split("|")] for x in DIALOGUE.splitlines())
    data.extend(["missing",i//10,x] for i,x in enumerate(MISSING.splitlines()))
    data.extend(["measure",kind,r,fmt] for kind in ("rms","peak","gain","offset","invert")
                for r in (44100,48000) for fmt in ("PCM_16","PCM_24","FLOAT","PCM_32"))
    data.extend(["transfer",style,case] for style in ("Pop R&B","Trap Soul","V-Pop","Mix")
                for case in ("mono","peak","timing","hook","groove","space","level","silent","stem","mix"))
    assert len(data)==len(set(map(tuple,data)))==240
    random.Random(SEED).shuffle(data)
    return data


def digest() -> str:
    return sha256(json.dumps(rows(),ensure_ascii=False).encode()).hexdigest()


def frozen() -> list[list]:
    if digest()!=(Path(__file__).parents[1]/"docs/v15/exam.sha256").read_text("utf8").strip():
        raise ValueError("exam changed")
    return rows()
