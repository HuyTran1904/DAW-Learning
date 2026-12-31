"""Local listening material. Pitches use MIDI numbers, notation is specified separately."""
from fastapi import APIRouter
from .classroom import Model, Note

router = APIRouter(prefix="/foundation")


class ListeningExample(Model):
    label: str
    notes: list[Note]
    beats: int
    bpm: int = 96
    ppq: int = 480
    unit: int = 4


class FoundationTopic(Model):
    unit_id: str
    title: str
    listen: str
    action: str
    examples: list[ListeningExample]


def note(pitch: int, at: float, duration: float = .45, velocity: int = 74,
         track: str = "Piano") -> Note:
    return Note(pitch=pitch, tick=round(at*480), length=round(duration*480),
                velocity=velocity, track=track)


def line(label: str, pitches: list[int], strong: int = 0) -> ListeningExample:
    return ListeningExample(label=label, beats=(len(pitches)+1)//2, notes=[
        note(p, i/2, velocity=50 if strong and i % strong else 88) for i, p in enumerate(pitches)
    ])


def layer(label: str, pitch: int = 60, length: float = 1.5,
          level: int = 62, voice: str = "Piano") -> ListeningExample:
    return ListeningExample(label=label, beats=4, notes=[
        note(36, 0, track="Kick"), note(36, 2, track="Kick"),
        note(pitch, .5, length, level, voice), note(pitch, 2.5, length, level, voice)])


def phrase(label: str, pitches: list[int]) -> ListeningExample:
    # Same quiet C-major voicing under both halves of the exercise.
    backing = [note(n, 0, 1.9, velocity=32) for n in (55, 60, 64)]
    return ListeningExample(label=label, beats=2, notes=backing + line(label, pitches).notes)


def balance(label: str, level: int, drums: bool = True) -> ListeningExample:
    melody = [note(60, i, 1.5, level) for i in (0, 2)]
    kicks = [note(36, i, track="Kick") for i in (0, 2)] if drums else []
    return ListeningExample(label=label, beats=4, notes=melody + kicks)


@router.get("/topics")
def topics() -> list[FoundationTopic]:
    major = [60,62,64,65,67,69,71,72]
    return [
        FoundationTopic(unit_id="Z02.03", title="Tách hai lớp",
            listen="Theo tiếng đàn sau trống. Đổi một thuộc tính rồi nghe lại mẫu gốc. MIDI ghi lệnh chơi, WAV giữ âm thanh đã phát.",
            action="Giữ cao độ, thử rút thời gian giữ. Đuôi tiếng có dừng ngay? Đổi nguồn để nghe âm sắc. Cùng lực MIDI vẫn có thể khác độ lớn.",
            examples=[layer("Gốc"),layer("Cao hơn",67),layer("Mạnh hơn",level=100),
                      layer("Ngắn hơn",length=.25),layer("Đổi nguồn",voice="Bass")]),
        FoundationTopic(unit_id="F01.03", title="Nhấn và nghỉ",
            listen="Trong 4/4, một phách đen chia hai móc đơn hoặc bốn móc kép. Dấu lặng giữ thời gian dù không có tiếng.",
            action="Đếm 3/4 thành ba nhóm đôi rồi 6/8 thành hai nhóm ba móc đơn. Gõ vào đầu nhóm. Thử chừa một vị trí mà vẫn vào đúng phách sau.",
            examples=[line("4/4 · 2+2+2+2",[65]*8,2),line("3/4 · 2+2+2",[65]*6,2),line("6/8 · 3+3",[65]*6,3)]),
        FoundationTopic(unit_id="F02.04",title="Khoảng cách trên phím",
            listen="Phím kề nhau cách một bán âm, hai bán âm là một cung. Đô♯ và Rê♭ cùng phím ở đây. Sau 12 bán âm ta gặp lại tên nốt.",
            action="Đếm cả hai tên đầu và cuối để gọi số quãng. Đô–Mi là ba trưởng (4 bán âm), Đô–Mi♭ là ba thứ (3). Tự tìm ba trưởng đi lên từ Rê.",
            examples=[line("Ba trưởng",[60,64]),line("Ba thứ",[60,63]),
                      line("Bốn đúng · 5",[60,65]),line("Năm đúng · 7",[60,67]),
                      line("Bốn xuống · 5",[60,55]),line("Quãng tám",[60,72])]),
        FoundationTopic(unit_id="F02.07",title="Tìm âm chủ",
            listen="Đô trưởng và La thứ tự nhiên tương đối dùng chung bảy tên nốt. Đô thứ tự nhiên cùng chủ với Đô trưởng nhưng hạ bậc 3, 6, 7.",
            action="Thử kết câu trên Đô rồi La. Âm nào cho cảm giác về nhà? Bậc I là mốc đếm. Thứ tự bước của thứ tự nhiên là 2 1 2 2 1 2 2 bán âm.",
            examples=[line("Đô trưởng",major),line("La thứ",[57,59,60,62,64,65,67,69]),
                      line("Đô thứ",[60,62,63,65,67,68,70,72]),line("Kết Đô",[64,62,60]),line("Kết La",[64,62,57])]),
        FoundationTopic(unit_id="F03.06",title="Từ mô-típ tới hai phần",
            listen="Trên nền Đô–Mi–Sol, thử nối Đô tới Mi bằng Rê ở giữa. Rê lướt qua, giữ nhịp và đổi hướng ở câu đáp.",
            action="Viết hai ô hỏi, hai ô đáp. Lặp thành tám ô, đổi kết. Sang tám ô sau, bớt một cú bass dưới kick và giữ dấu nhịp của ý đầu.",
            examples=[phrase("Hỏi",[72,74,76,74]),phrase("Đáp",[76,74,72,72])]),
        FoundationTopic(unit_id="F05.08",title="Cân và kiểm lại",
            listen="Theo tiếng đàn khi trống vào. Mute từng lớp nghi vấn, giảm một fader trên bản sao rồi ghép lại. Kiểm xem chỗ khác có mất điểm tựa.",
            action="Lưu A và B, xuất cùng đoạn. Qua bài so WAV, cân mức nghe và đảo thứ tự. Chỉ giữ sửa nếu còn nghe khác ở cả hai lượt.",
            examples=[balance("Đàn riêng",35,False),balance("Thêm trống",35),
                      balance("Tăng đàn",62)]),
    ]
