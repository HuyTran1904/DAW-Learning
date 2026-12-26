"""Authoring prompts only. Not candidates, transcripts, human reviews or test questions."""
from pathlib import Path
import csv
import os

WORK={
    "R&B":(
        "Giữ bass, xin giảm quãng nhảy bè trên|Em là đại từ hay E minor|Xin nghe nốt màu rồi hủy|Đổi sang Neo-Soul nhưng giữ nốt gốc",
        "Dm7 giữ F sang Bbmaj7|Nghe nốt C trong Dm7|Rải tay phải không dời bass|Vocal và bè đáp luân phiên|Khoảng nghỉ trước câu hát|Giữ pedal ngắn qua đổi hợp âm|Gõ phách đều dưới vocal tự do|So đảo hợp âm ở âm vực thấp|Dùng chung nốt A khi đổi bè|Điểm vào nhạc cụ đáp sau lead|Chọn take giữ phụ âm cuối|Tự kiểm pocket với click",
        "MIDI clap sau phách có chủ ý|Giữ đuôi sustain qua ranh giới|Bản phối chỉ có stereo nhưng hỏi bè thấp|Nốt chung đã đúng, không sửa"),
    "Trap":(
        "Chỉ đổi mật độ hi-hat|Chia ba hay nhịp 3/4|Đổi tempo nhưng không kéo audio|Hoàn tác sau yêu cầu giữ nguyên kick",
        "Chia đôi hi-hat cuối câu|Khoảng trống trước snare|Kiểm đuôi 808 trên loa nhỏ|Nhấn velocity hi-hat xen kẽ|Nghe kick và sub riêng|Snare half-time trên phách 3|Gõ lại câu móc kép|Vẽ đường trượt cao độ trên bản sao|Kiểm mono trước thêm stereo|Thử cắt nhạc trước drop|Giữ giai điệu khi đổi nền trống|Đo mức đỉnh bản xuất chưa limiter",
        "Hat dư ở phách 4|Tempo map đổi giữa bài|Mốc đầu stem bass khác kick|Thay gain mà onset giữ nguyên"),
    "Modern Pop":(
        "Chỉ đổi điểm vào hook|Muốn MIDI chứ không phải WAV|Xin rút intro hai ô hay còn hai ô|Giữ giọng khi thử hook Ballad",
        "Đệm bốn nhát vào hook|Đánh đón trước phách ba|Bỏ đệm ở cuối câu hát|Nhắc lại motif có đổi tiết tấu|Thu double vocal so với bản sao|Nghe chuyển verse sang điệp khúc|Tự đánh dấu pickup|Tách phụ âm nối take|Kiểm tiếng thở sau comping|Cân mức A/B trước chọn EQ|Xuất cùng điểm đầu trên Playlist|Đánh giá độ rõ lời ở mức nhỏ",
        "Sai điểm kết bản B|WAV im lặng đầu bài|Đếm onset phần hook đúng|Khác BPM giữa hai bản"),
}


def write(folder:Path)->int:
    prompts=set()
    with (folder/"calibration.csv").open("x",encoding="utf-8-sig",newline="") as f:
        out=csv.writer(f)
        out.writerow(["status","task","context","brief","input","reference","permitted edits","forbidden edits",
                      "origin","rights","evidence","unit","limit","answer","recheck","author","independent review"])
        for style,tasks in WORK.items():
            for task,items,n in zip(("intent","teaching","review"),tasks,(4,12,4),strict=True):
                if len(items.split("|"))!=n:
                    raise ValueError("wrong distribution")
                for title in items.split("|"):
                    prompts.add(title)
                    out.writerow(["worksheet only",task,style,title,*([""]*13)])
    if len(prompts)!=60:
        raise ValueError("duplicate brief")
    return len(prompts)


if __name__=="__main__":
    print("worksheets only",write(Path(os.environ["DAW_RUN"])))
