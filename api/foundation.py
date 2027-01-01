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

class PathLesson(Model):
    title: str
    unit: str
    skill: str
    listen: str
    examples: list[ListeningExample]
    question: str
    choices: list[str]
    correct: int
    reason: str
    project: str


def stack(label: str, *chords: list[int]) -> ListeningExample:
    return ListeningExample(label=label, beats=2*len(chords),
        notes=[note(p, 2*i, 1.8, 54) for i,c in enumerate(chords) for p in c])


def pulse(label: str, offsets: list[float]) -> ListeningExample:
    return ListeningExample(label=label,beats=4,notes=[
        note(36,i,track="Kick") for i in range(4)]+[
        note(39,i,.18,80,track="Clap") for i in offsets])


@router.get("/path")
def learning_path() -> list[PathLesson]:
    items=[]
    def add(title: str, unit: str, skill: str, listen: str, examples: list[ListeningExample],
            question: str, choices: list[str], correct: int, reason: str, project: str) -> None:
        items.append(PathLesson(title=title, unit=unit, skill=skill, listen=listen, examples=examples,
                                question=question, choices=choices, correct=correct, reason=reason, project=project))
    add("Nhịp","F01.03","grid","Bốn cú trầm là bốn phách một ô 4/4. BPM là số phách mỗi phút. Gõ theo trống, chú ý khoảng nghỉ ở cuối.",
        [pulse("Chia đôi",[0,.5,1,1.5,2,2.5]), pulse("Chia ba",[i/3 for i in range(9)]),
         pulse("Swing",[0,2/3,1,1+2/3,2,2+2/3]),pulse("Đảo phách",[0,1.5,2.5])],
        "Khi chuyển từ chia đôi sang swing ở đây, điều gì dời đi?",["Cả trống trầm","Cú vỗ giữa phách"],1,
        "Vỗ giữa lùi từ nửa tới hai phần ba phách. Hai đầu phách đứng yên. Đảo phách nhấn chỗ yếu, có thể bỏ qua mốc mạnh.",
        "Đặt lại ba tiếng trên lưới. Giữ phách một, thử bỏ cú sau trong ô 4 rồi đổi một điểm nhấn.")
    add("Cao độ","F02.04","interval","Mười hai bán âm lên một quãng tám. Dấu ♯ nâng một phím, ♭ hạ một phím. Hai bước liền là một cung.",
        [line("Bốn tăng",[60,66]),line("Năm giảm",[60,66]),line("Đảo hướng",[66,60])],
        "Từ Đô lên quãng năm giảm, viết tên đích nào?",["Sol♭","Fa♯"],0,
        "Đếm Đô Rê Mi Fa Sol là năm tên. Fa♯ cũng cách sáu bán âm nhưng là bốn tăng. Chỉ nghe không tách được hai tên.",
        "Chơi lại từ Rê. Trong câu hai ô, giữ thời điểm từng nốt rồi đổi riêng cao độ cuối.")
    add("Giọng","F02.07","scale","Hóa biểu ghi dấu hóa dùng chung. Sol trưởng có Fa♯. Mi thứ tự nhiên là giọng tương đối, cùng bộ nốt nhưng đổi âm chủ.",
        [line("Về Sol",[67,69,71,66,67]),line("Về Mi",[67,69,71,66,64]),line("Sol thứ tự nhiên",[67,69,70,72,74,75,77,79])],
        "Giữ Sol làm chủ âm, đổi từ trưởng sang thứ tự nhiên. Hạ những bậc nào?",["2, 4, 6","3, 6, 7"],1,
        "So Si với Si♭, Mi với Mi♭ và Fa♯ với Fa. Đổi nốt cuối một mình chưa chứng minh đổi giọng.",
        "Thử hai kết cùng độ dài. Nghe từ giữa câu rồi tự chọn điểm về.")
    shapes={"Trưởng":[0,4,7],"Thứ":[0,3,7],"Giảm":[0,3,6],"Tăng":[0,4,8],"sus2":[0,2,7],"sus4":[0,5,7]}
    add("Hợp âm","F03.01","chord","Giữ gốc Đô. So nốt ba ở trưởng và thứ, nốt năm ở tăng và giảm. Với sus, thay nốt ba bằng bậc hai hoặc bốn.",
        [stack(k,[60+i for i in v]) for k,v in shapes.items()]+[stack("Đảo một",[64,67,72])],
        "Mi–Sol–Đô, nốt nào là bass?",["Mi","Đô"],0,
        "Bass là tiếng thấp nhất. Gốc vẫn là Đô. So hai khối trưởng và đảo một rồi lần theo phím thấp.",
        "Sang F03.02, dựng ii rồi chuyển một nốt lên quãng tám. Kiểm lại bass trước khi nối.")
    add("Nối bè","F03.03","chord","Trong Đô trưởng, ii có thể dẫn sang V rồi về I. So hai cách đệm cho cùng nốt Sol ở trên. Nghe Si lên Đô ở V–I.",
        [stack("V → I",[55,59,62,79],[52,60,64,79]),stack("V → vi",[55,59,62,79],[57,60,64,79]),stack("ii → V → I",[53,57,62],[55,59,62],[55,60,64])],
        "Trong ii → V của mẫu, phím nào giữ nguyên?",["Fa","Rê"],1,
        "Rê 62 ở cả hai khối. Đổi quãng tám giữ tên nhưng làm bè di chuyển. Cách kết còn tùy giai điệu.",
        "Đệm bốn ô. Thử hai đường bass cho cùng bè trên, giữ cách nối phù hợp chỗ lấy hơi.")
    add("Viết câu","F03.06","repair","Nghe dấu nhịp của mô-típ. Trên nền Đô trưởng, Rê nằm ngoài hợp âm, lướt từ Đô sang Mi.",
        [phrase("Hỏi",[72,74,76,74]),phrase("Đáp",[76,74,72,72]),phrase("Thay nốt lướt",[72,72,76,74])],
        "Giữa vế hỏi và đáp, đặc điểm nào giữ nguyên?",["Nhịp vào","Hướng đi"],0,
        "Bốn lần vào giống nhau dù hướng đổi. Đừng xóa nốt ngoài hợp âm trước khi nghe đích nó dẫn tới.",
        "Viết hai ô hỏi, hai ô đáp. Cho bass bám kick rồi dời một cú. Nối thành hai phần khác nhau.")
    add("Thứ hòa âm","F02.07","scale","Từ La thứ tự nhiên nâng bậc bảy riêng một bán âm.",
        [line("Tự nhiên",[64,65,67,69]),line("Hòa âm",[64,65,68,69]),stack("V → i",[52,56,59],[57,60,64])],
        "Nốt nào biến Mi thứ thành Mi trưởng ở đây?",["Sol♯","Fa♯"],0,"Nghe riêng Sol♯ lên La. Khoảng Fa tới Sol♯ rộng ba bán âm.",
        "Thử dùng V trưởng ngay trước i rồi so với v thứ.")
    add("Thứ giai điệu","F02.07","scale","Theo quy ước cổ điển ở đây, đi lên nâng 6 và 7, đi xuống dùng thứ tự nhiên. Trong jazz thường giữ dạng lên ở cả hai hướng.",
        [line("Đi lên",[57,59,60,62,64,66,68,69]),line("Đi xuống",[69,67,65,64,62,60,59,57])],
        "Khi đi xuống trong mẫu, La đi tới đâu?",["Sol♯","Sol"],1,"Phát ngược hai phím đầu của lượt xuống rồi so cặp kết lượt lên.",
        "Viết lại đuôi câu theo cả hai quy ước rồi ghi rõ lựa chọn.")
    add("Ngũ cung","F02.10","scale","Từ Đô trưởng, tạm bỏ bậc bốn và bảy. Giữ đúng độ dài ô khi bớt nốt.",
        [line("Đô trưởng ngũ cung",[60,62,64,67,69,72]),line("La thứ ngũ cung",[57,60,62,64,67,69])],
        "Hai thang này khác nhau rõ nhất ở đâu?",["Điểm tựa","Số nốt khác tên"],0,"Cùng năm tên Đô Rê Mi Sol La. Ngân nốt đầu khi nghe để thử điểm tựa.",
        "Giới hạn câu đáp trong năm tên này và thử đổi nhịp.")
    add("Vòng quãng năm","A02.01","interval","Đi theo chiều thêm dấu thăng từ Đô, mỗi lần lên năm đúng rồi đưa về vùng dễ nghe.",
        [line("Đô → Sol → Rê → La",[60,67,62,69]),line("Fa → Đô → Sol",[65,60,67])],
        "Từ Sol trưởng lên một bước trên vòng là giọng nào?",["La trưởng","Rê trưởng"],1,
        "Sol lên Rê là bảy bán âm. Rê trưởng giữ Fa♯ và thêm Đô♯. Mẫu có hạ quãng tám.",
        "Giữ hợp âm Sol khi thử chuyển từ Đô trưởng sang Rê trưởng, rồi tìm một cách xác nhận giọng mới.")
    add("Hợp âm bảy","A01.06","chord","So bậc ba và bảy trên cùng gốc Đô. Để ý tiếng trên cùng trước khi đổi nốt ba.",
        [stack("Cmaj7",[60,64,67,71]),stack("C7",[60,64,67,70]),stack("Cm7",[60,63,67,70])],
        "Từ bảy trưởng sang bảy át cùng gốc, nốt nào hạ?",["Si","Mi"],0,
        "C7 giữ Mi và dùng Si♭. Hạ thêm Mi còn Mi♭ mới thành Cm7. Thử C7 về Fa.",
        "Thêm một nốt bảy vào nền rồi nghe xem có tranh chỗ giai điệu.")
    add("Ba trên hai","F01.03","grid","Chia cùng một khoảng thành sáu phần. Lớp ba vào ở 1, 3, 5. Lớp hai vào ở 1, 4.",
        [ListeningExample(label="Hai lớp",beats=4,notes=[note(36,t,track="Kick") for t in (0,2)]+[note(39,t,track="Clap") for t in (0,4/3,8/3)])],
        "Trong một chu kỳ, hai lớp trùng ở đâu?",["1 và 4","Chỉ 1"],1,
        "Gõ tay trái hai lần, tay phải ba lần. Cùng trở lại ở đầu chu kỳ sau. Đừng chạy nhanh hơn ở cú giữa.",
        "Thử một chu kỳ trước điểm đổi phần rồi bỏ đi để so.")
    return items

CHORDS = {"Theo bậc": [],"Trưởng":[0,4,7],"Thứ":[0,3,7],"Giảm":[0,3,6],"Tăng":[0,4,8],
          "sus2":[0,2,7],"sus4":[0,5,7],"maj7":[0,4,7,11],"m7":[0,3,7,10],"7":[0,4,7,10]}
SCALES = {"Trưởng":[0,2,4,5,7,9,11],"Thứ tự nhiên":[0,2,3,5,7,8,10],
          "Thứ hòa âm":[0,2,3,5,7,8,11],"Thứ giai điệu đi lên":[0,2,3,5,7,9,11]}


class LabChord(Model):
    root: int
    pitches: list[int]
    scale: list[int]
    qualities: list[str]
    modes: list[str]


@router.get("/voicing")
def voicing(tonic: int=0, mode:int=0, degree:int=1, quality:int=0, inversion:int=0) -> LabChord:
    from fastapi import HTTPException
    if not (0<=tonic<12 and 0<=mode<len(SCALES) and 1<=degree<=7 and 0<=quality<len(CHORDS) and 0<=inversion<=3):
        raise HTTPException(422, "Kiểm tra giọng, bậc và thế đảo.")
    scale = list(SCALES.values())[mode]
    extended = [48+tonic+s+12*i for i in (0,1) for s in scale]
    root = extended[degree-1]
    form = list(CHORDS.values())[quality]
    pitches = [root+x for x in form] if form else [extended[degree-1+i] for i in (0,2,4)]
    for _ in range(min(inversion,len(pitches)-1)):
        pitches.append(pitches.pop(0)+12)
    while max(pitches)>83:
        pitches = [x-12 for x in pitches]
    return LabChord(root=root%12, pitches=pitches,scale=extended[:7], qualities=list(CHORDS), modes=list(SCALES))
