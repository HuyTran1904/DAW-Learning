"""First actions for specific studio tasks, with a live chapter selected separately."""
from coach.chord_search import _spell
from coach.studio_task import Task
from coach.practice_score import harmony
from .mix_coach import Advice


def ask_task(task: Task) -> Advice:
    prompts = {
        "export-help": ("Bạn đang xuất định dạng nào, dừng ở bước nào và thấy thông báo gì?",
                        "Giữ dự án đang mở. Cho biết phiên bản và loại Trial. Xuất bản nghe, tách stem, xuất MIDI và mở lại dự án là các thao tác khác nhau.",
                        ["Xuất WAV không thấy file","Xuất WAV riêng từng Insert","Xuất nốt MIDI trong FL Studio"]),
        "choose-editor-fl": ("Bạn vừa chọn tất cả ở Piano Roll hay Playlist?",
                             "Đừng nhấn Delete. Chọn đúng cửa sổ để xem cách bỏ chọn.",
                             ["Bỏ chọn trong Piano roll","Bỏ chọn trong Playlist"]),
        "choose-trim": ("Bạn muốn cắt nốt MIDI, clip trên Playlist hay tệp âm thanh?",
                        "Giữ bản gốc và tạo bản sao trước khi cắt. Có thể hoàn tác ngay nếu mất phần đầu.",
                        ["Cắt đoạn thừa nốt MIDI","Cắt đoạn thừa clip Playlist","Cắt đoạn thừa file âm thanh"]),
    }
    title,action,choices=prompts[task.action]
    return Advice(scope="missing",topic=task.action,summary=title,next_action=action,choices=choices,
                  verify="",limitations=["Chưa thay đổi dự án."])


def progression(task: Task) -> tuple[str,str,str,str]:
    root=task.key or "A"
    bars=task.bars if task.bars is not None else 4
    note=dict(zip("CDEFGAB", "Đô Rê Mi Fa Sol La Si".split()))[root[0]]
    name=note+{"":"","#":" thăng","b":" giáng"}[root[1:]]+(" trưởng" if task.mode=="major" else " thứ")
    chords=[_spell(root,d,s)+suffix for d,s,suffix in harmony(task.mode=="major")]
    title=f"Vòng {task.style or 'hợp âm'} · {bars} ô nhịp ở giọng {name}"
    example=" → ".join(chords[:bars])
    action=f"Trong Piano roll, thử {example}. Mỗi ô một hợp âm."
    if bars>4:
        action+=f" Lặp vòng đến hết ô {bars}, đổi tiết tấu ở lượt sau."
    explanation="Ví dụ tự soạn. " + ("Tạm chọn La thứ vì dễ thử trên phím trắng. " if not task.key else "")
    explanation+=f"Hợp âm {chords[0]} là điểm tựa. Các hợp âm đều trong giọng {'trưởng' if task.mode=='major' else 'thứ tự nhiên'}. Nghe cảm giác trở về {chords[0]} khi lặp."
    return title, action, explanation, "Hát một nốt kết trên hợp âm đầu. Đổi cách nhấn, giữ nguyên nốt rồi nghe xem câu có dễ hát hơn không."


def present(task: Task, answer: Advice) -> None:
    if task.action=="compose":
        lines=progression(task)
    elif task.action.startswith("clear-"):
        editor="Piano roll" if task.action.endswith("roll") else "Playlist"
        from .windows14 import SELECT
        lines=(SELECT.summary,SELECT.step,SELECT.why,SELECT.check) if editor=="Piano roll" else (
               f"Bỏ chọn trong {editor}",f"Đưa {editor} lên trước và nhấn Ctrl+D để bỏ chọn.",
               "Ctrl+A chọn tất cả. Bạn chỉ cần hủy vùng chọn, không cần xóa nội dung.",
               "Kiểm tra màu chọn biến mất và các nốt hoặc clip vẫn còn nguyên.")
    elif task.action=="meter":
        n,d=task.meter.split("/")
        lines=(f"Đặt số chỉ nhịp {task.meter} trong FL Studio",
               f"Mở Project General Settings, chọn Set as time signature rồi đặt số trên {n}, số dưới {d}.",
               "Thử trên dự án trống trước khi đổi nhịp của bài đã có nốt.",
               "Đếm theo một ô trên lưới rồi đối chiếu lại hai số.")
    elif task.action=="project":
        answer.first_song=True
        answer.song_style={"Trap":"trap","Modern Pop":"pop","Pop Ballad":"ballad","R&B":"rnb",
                           "Pop R&B":"rnb","Neo-Soul":"neo"}.get(task.style,"")
        lines=(f"Làm bài {task.style} từ dự án trống",
               "Mở Làm bài nhạc đầu tiên ở Học tập. Bạn đã có giai điệu hoặc bản thu chưa? Nếu chưa, tạo Pattern và thử bốn ô hợp âm trên Piano roll.",
               "Thêm trống và bass, hát một hook ngắn, xếp đoạn trong Playlist rồi cân tiếng và xuất bản nghe.",
               "Lưu một bản riêng. Nghe lại phần chuyển từ lời sang điệp khúc và ghi một điều muốn sửa.")
    elif task.action in ("trim-audio","trim-clip"):
        lines=("Cắt phần thừa trên bản sao trong Playlist",
               "Đặt bản sao vào Playlist. Dùng Slice tại điểm kết rồi bỏ riêng phần đuôi trên bản sao.",
               "Giữ tệp âm thanh gốc. Cắt clip trên Playlist chỉ thay đoạn dùng trong bài.",
               "Nghe từ trước vết cắt qua chỗ kết. Hoàn tác nếu mất âm cuối.")
    else:
        lines={
            "resize-note":("Đổi độ dài nốt trong Piano roll","Dùng Draw kéo cạnh phải nốt. Kéo sang phải để tăng độ dài, sang trái để giảm.",
                           "Tránh kéo thân nốt vì sẽ dịch điểm bắt đầu.","Nghe lại cùng phách và kiểm tra đầu nốt không đổi."),
            "trim-note":("Rút ngắn nốt MIDI trong Piano roll","Trên bản sao, dùng Draw kéo cạnh phải nốt về bên trái.",
                         "Giữ nguyên đầu nốt để không lệch nhịp.","Nghe với máy đếm rồi hoàn tác nếu nốt bị cụt."),
            "select":("Chọn nốt hay chọn thời gian trong Piano roll?",
                      "Để chọn nốt, dùng Select kéo khung quanh thân nốt. Để lặp một khoảng thời gian, chọn đoạn trên thước phía trên.",
                      "Khung quanh nốt giới hạn phần sẽ chỉnh. Vùng trên thước giới hạn thời gian phát.",
                      "Nhìn xem nốt đổi màu hay thước sáng lên, rồi phát thử."),
            "render":("Kiểm tra bản xuất chưa tìm thấy",
                      "Chọn một thư mục có thể ghi, đặt tên mới và kiểm tra định dạng. Thử xuất WAV ngắn, ghi lại thông báo nếu có.",
                      "Chọn Song và kiểm tra vùng trên Playlist cùng Total Time. Vùng rỗng hoặc sai mốc có thể cho bản nghe khác dự kiến.",
                      "Sau khi render xong, mở thư mục đích, kiểm tra tên và đuôi tệp rồi nghe đầu và cuối."),
            "separate":("Kick và 808 có trùng đầu tiếng hay chồng đuôi?",
                        "Solo từng bè rồi bật cả hai. Giữ kick cố định và thử rút riêng đuôi 808 trước cú kick kế tiếp.",
                        "Trùng thời điểm, đuôi kéo dài và che phổ là ba khả năng khác nhau. Chưa có hai stem cùng mốc để đo.",
                        "So cùng đoạn và mức nghe, hoàn tác nếu mất độ nảy. Nếu vẫn khó phân biệt, thử nghe riêng dải trầm."),
            "together":("Thử cho kick và 808 vào chung phách","Đặt đầu một nốt 808 cùng đầu kick. Giữ nguyên độ dài.",
                        "Đây là một lựa chọn tiết tấu.","Dịch riêng nốt bass và nghe lại xem cách nào hợp câu hơn."),
            "double":("Làm dày vocal bằng một lượt thu đúp",
                      "Thu lại cùng câu thành một bè phụ, kéo nhỏ dưới giọng chính. So với bản đơn ở cùng mức nghe.",
                      "Hai lần hát tạo khác biệt nhỏ ở đầu chữ. Chép lại cùng tệp chủ yếu làm tăng mức.",
                      "Bật tắt bè phụ. Nếu lời mờ hoặc phụ âm tách đôi, hạ bè hoặc thu lại câu đó."),
        }[task.action]
    answer.summary,answer.next_action,answer.explanation,answer.verify=lines
    answer.practice="Thử trên bản sao, so với bản đầu rồi hoàn tác nếu kết quả không hợp mục tiêu."
    answer.limitations=["Hướng dẫn thực hành tự soạn. Nguồn hỗ trợ nguyên lý hoặc thao tác liên quan. Chưa đo bài của bạn."]
