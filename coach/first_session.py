"""Local starter lesson content and resumable learner notes."""
from pathlib import Path

from .history import database
from .lesson_search import lesson_matches
from .starter_project import starter_audio as starter_audio

LEVELS = ("Mới bắt đầu", "Đã thử", "Thường xuyên thực hành")


def initial_goal(profile: dict[str, str]) -> tuple[str, str]:
    for field, reason in (("short", "mục tiêu tuần này"), ("long", "mục tiêu dài hạn")):
        matches = lesson_matches(profile.get(field, "")[:300])
        if matches:
            return matches[0], f"Từ khóa trùng với {reason}."
    for field, skill, label in (("daw", "signal_flow", "DAW"), ("theory", "pulse", "nhạc lý"),
                                ("piano", "piano_triads", "keyboard"), ("voice", "mic_placement", "thanh nhạc")):
        if profile.get(field) == LEVELS[0]:
            return skill, f"Bạn chọn mức mới bắt đầu ở phần {label}."
    if profile.get("daw") not in LEVELS:
        return "signal_flow", "Chưa có thông tin về kinh nghiệm sử dụng DAW."
    return "gain_staging", "Bắt đầu bằng kiểm tra mức tín hiệu trên một bản xuất."


def profile_minutes(value: str) -> int:
    return int(value) if value.isdecimal() and len(value) <= 3 and 1 <= int(value) <= 240 else 20


STEPS = (
    ("workspace", "Mở FL Studio", "Tìm Channel Rack, Piano roll, Playlist và Mixer trong menu View. Mở từng cửa sổ rồi quay lại Channel Rack."),
    ("project", "Tạo dự án", "Chọn File → New. Đặt tempo 120 BPM và dùng Save as lưu dự án Buoi-01.flp trong thư mục riêng."),
    ("rack", "Chọn âm trống", "Trong Browser → Packs → Drums, kéo một kick và một clap vào Channel Rack. Bấm nghe từng âm."),
    ("beat", "Viết một ô trống", "Trong 16 bước của Pattern 1, bật kick ở bước 1, 5, 9, 13 và clap ở 5, 13. Phát ở chế độ PAT rồi đếm bốn phách."),
    ("notes", "Vẽ nốt", "Thêm FL Keys bằng nút +. Mở Piano roll, vẽ Đô (MIDI 72) ở phách 1 và Sol (MIDI 79) ở phách 3. Mỗi nốt dài hai phách. Phát lại và hát theo."),
    ("playlist", "Xếp đoạn nhạc", "Trong Playlist, chọn Pattern 1 và đặt ở đầu ô 1 và ô 2. Chuyển sang SONG rồi phát từ đầu."),
    ("mixer", "Kiểm tra đường tiếng", "Chọn kick, mở Mixer, chọn Insert trống và nhấn Ctrl+L. Phát SONG, quan sát meter Insert và Master. Mute rồi bật lại Insert để nghe riêng tác động."),
    ("export", "Xuất hai WAV", "File → Export → Wave file, chọn Full song và lưu A.wav. Hạ fader kick, xuất B.wav cùng điểm đầu và cuối."),
    ("analyze", "Đọc kết quả", "Mở Audio Analyzer, chọn A.wav và xem sample peak. Lặp lại với B.wav. Peak cho biết mẫu lớn nhất; hãy nghe để xác định tiếng kick có dễ phân biệt hơn không."),
    ("compare", "Tự đánh giá", "Mở So sánh tham chiếu, nạp A và B, bật cân mức và nghe cùng một đoạn. Ghi thời điểm, thay đổi nghe được và bản bạn muốn giữ."),
)


def load_session(path: Path) -> dict[str, str]:
    with database(path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS first_session (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        return dict(conn.execute("SELECT key,value FROM first_session"))


def save_session(path: Path, fields: dict[str, str]) -> None:
    with database(path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS first_session (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        conn.executemany("INSERT OR REPLACE INTO first_session(key,value) VALUES (?,?)", fields.items())
