"""Starter curriculum in prerequisite-first order. IDs are stable storage keys."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Skill:
    id: str
    title: str
    level: str
    prerequisites: tuple[str, ...]
    objective: str
    assignment: str
    assessment: str


SKILLS = (
    Skill("signal_flow", "Đường đi tín hiệu", "Cơ bản", (),
          "Lần theo tín hiệu từ đầu vào qua track và master đến đầu ra.",
          "Thu một câu ngắn. Vẽ sơ đồ đường tín hiệu và đánh dấu từng nơi có meter.",
          "Mute track rồi phát lại. Giải thích vì sao meter ở đầu vào và master có thể phản ứng khác nhau."),
    Skill("gain_staging", "Gain staging", "Cơ bản", ("signal_flow",),
          "Phân biệt mức thu đầu vào với mức phát lại trên fader.",
          "Thu một câu vocal khô hai lần, giảm input gain ở lần hai. Lưu hai WAV trong cùng dự án.",
          "So sánh peak và số mẫu chạm ngưỡng trong Lịch sử dự án. Cân mức nghe rồi mô tả khác biệt."),
    Skill("level_balance", "Cân bằng âm lượng", "Cơ bản", ("gain_staging",),
          "Dùng fader để đặt vocal và piano ở hai vai trò chính và đệm.",
          "Xuất hai bản của cùng một đoạn, chỉ thay đổi fader piano. Ghi vị trí fader của từng bản.",
          "Nghe ở mức phát tương đương. Chỉ ra một câu hát rõ hơn hoặc khó nghe hơn và giải thích lựa chọn."),
    Skill("spectrum", "Đọc phổ tần", "Cơ bản", ("signal_flow",),
          "Liên hệ vùng năng lượng trên phổ với cao độ và âm sắc nghe được.",
          "Xuất riêng hai nốt piano cách nhau một quãng tám. Mở từng WAV trong Audio Analyzer.",
          "Đối chiếu vị trí các đỉnh phổ, phân biệt tần số cơ bản với họa âm và mô tả điều nghe thấy."),
    Skill("eq", "EQ trong bản phối", "Trung cấp", ("level_balance", "spectrum"),
          "Chọn một thay đổi EQ dựa trên cả phép nghe trong bản phối và dữ liệu phổ.",
          "Dùng bản vocal và piano đã cân bằng. Xuất một bản gốc và một bản có đúng một thay đổi EQ.",
          "Cân mức nghe và so sánh hai bản. Ghi vùng tần số đã chỉnh, tác động nghe được và lý do giữ hoặc bỏ thay đổi."),
    Skill("pulse", "Phách và nhịp 4/4", "Cơ bản", (),
          "Giữ phách đều qua điểm chuyển ô nhịp và nhận biết phách đầu.",
          "Chọn tempo thoải mái, đếm thành tiếng rồi thu tám ô gõ tay cùng click.",
          "Nghe lại hai ô đầu và hai ô cuối; đánh dấu một lần đi trước hoặc sau click và thu lại."),
    Skill("piano_triads", "Hợp âm ba trên piano", "Cơ bản", ("pulse",),
          "Tạo hợp âm trưởng và thứ rồi đổi hợp âm đúng phách.",
          "Chơi C–Am–F–G, mỗi hợp âm một ô nhịp. Thu hai vòng và ghi tên các nốt.",
          "Nghe từng lần chuyển, xác nhận các nốt và chỉ ra lần ngắt quãng dài nhất."),
    Skill("voice_leading", "Thế đảo và dẫn bè", "Trung cấp", ("piano_triads",),
          "Giữ nốt chung và chọn thế đảo để giảm bước nhảy giữa các hợp âm.",
          "Thu vòng hợp âm ở thế gốc rồi thu lại với ít nhất hai thế đảo.",
          "Ghi đường đi của nốt cao nhất và nghe hai bản để giải thích một lựa chọn thế đảo."),
    Skill("groove", "Lập trình groove trống và bass", "Trung cấp", ("pulse", "signal_flow"),
          "Phối hợp kick và bass để tạo điểm nhấn rõ trong một vòng nhịp.",
          "Lập trình tám ô nhịp; xuất hai bản chỉ khác vị trí hoặc độ dài một nốt bass.",
          "Chỉ ra ô nhịp đã sửa và mô tả ảnh hưởng khi nghe bass cùng kick."),
    Skill("vocal_comp", "Thu và ghép câu vocal", "Trung cấp", ("gain_staging",),
          "Chọn take và tạo điểm nối giữ được nhịp, sắc thái và hơi thở.",
          "Thu hai take cùng một câu. Ghép một bản comp và ghi lại vị trí cắt.",
          "Nghe riêng và trong nền nhạc; đánh dấu tiếng click hoặc nhịp thở bất thường rồi sửa một điểm nối."),
    Skill("arrangement", "Phối đoạn verse và chorus", "Trung cấp", ("voice_leading", "groove"),
          "Tạo tương phản giữa hai đoạn bằng tiết tấu và mật độ nhạc cụ.",
          "Dựng verse và chorus tám ô mỗi đoạn. Giữ lại một motif khi thay đổi phần đệm.",
          "Đánh dấu điểm vào chorus và mô tả hai thay đổi nghe được khi chuyển đoạn."),
    Skill("demo_qc", "Hoàn thiện demo Pop", "Nâng cao", ("arrangement", "vocal_comp", "eq"),
          "Đánh giá bản phối hoàn chỉnh theo mục tiêu nghệ thuật và yêu cầu kỹ thuật của dự án.",
          "Xuất demo, chọn reference và ghi ba mốc cần nghe lại. Sửa một vấn đề rồi lưu phiên bản mới.",
          "Nghe so sánh ở cùng loudness, ghi mốc thời gian và lý do giữ phiên bản cuối vào portfolio."),
)
BY_ID = {skill.id: skill for skill in SKILLS}


def next_skills(skill_id: str) -> list[Skill]:
    return [skill for skill in SKILLS if skill_id in skill.prerequisites]
