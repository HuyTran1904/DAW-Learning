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
)
BY_ID = {skill.id: skill for skill in SKILLS}


def next_skills(skill_id: str) -> list[Skill]:
    return [skill for skill in SKILLS if skill_id in skill.prerequisites]
