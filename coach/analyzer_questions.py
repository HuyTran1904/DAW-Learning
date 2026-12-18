"""Constrain local question routing to evidence available in the Analyzer."""
from dataclasses import dataclass

from .acoustics import db, interpolated_peak
from .audio import Report
from .lesson_search import normalize
from .mono_check import describe_mono, weakest_mono
from .tutor import answers


TERMS = {
    "Peak và clipping": ("peak", "clipping", "clip", "cham nguong", "vo tieng", "dinh mau", "qua tai"),
    "Loudness": ("loudness", "lufs", "do lon", "am luong tich hop"),
    "Phân bố phổ": ("nang luong", "dai tan", "pho tan", "spectrum", "phan bo pho", "frequency band"),
    "Bài tập và kiểm chứng": ("bai tap", "luyen gi", "luyen tiep", "thuc hanh", "exercise", "kiem chung"),
    "Giới hạn phép đo": ("gioi han", "limitations", "do tin cay"),
    "Mức RMS": ("rms", "muc trung binh"),
    "Đỉnh nội suy": ("true peak", "intersample peak", "dinh noi suy", "dinh giua cac mau"),
    "Gộp mono": ("mono", "triet pha", "nguoc cuc", "fold down"),
}
UNSUPPORTED = ("hop am", "chord", "thanh nhac", "singing technique", "hat hay", "cham diem", "ban quyen",
               "copyright", "sang tac", "giai dieu hay", "bpm", "dien cam", "loi bai hat")


@dataclass(frozen=True)
class Routing:
    topics: tuple[str, ...]
    source: str


def candidates(question: str) -> tuple[str, ...]:
    text = f" {normalize(question)} "
    if any(f" {term} " in text for term in UNSUPPORTED):
        return ()
    hits = []
    for topic, terms in TERMS.items():
        if any(f" {term} " in text for term in terms):
            hits.append(topic)
    if "Đỉnh nội suy" in hits and "Peak và clipping" in hits:
        remaining = text.replace(" true peak ", " ").replace(" intersample peak ", " ")
        if not any(f" {term} " in remaining for term in TERMS["Peak và clipping"]):
            hits.remove("Peak và clipping")
    return tuple(hits)


def resolve(question: str, selected: str | None = None) -> Routing:
    topics = candidates(question)
    if not topics:
        return Routing((), "Chưa tìm được phép đo phù hợp trong mục này.")
    if selected in topics:
        return Routing((selected,) + tuple(t for t in topics if t != selected),
                       "Ollama chọn chủ đề phù hợp. Số đo do Analyzer tính.")
    return Routing(topics, "Đối chiếu bằng từ khóa và số đo cục bộ.")


def explain(report: Report, topic: str) -> str:
    if topic == "Mức RMS":
        rms = db(report.rms)
        if rms is None:
            return "Mẫu giải mã đều bằng 0. RMS theo dBFS không xác định. Kiểm tra mute rồi xuất lại."
        return (f"RMS toàn tệp {rms:.2f} dBFS. Mức này không đại diện cho từng câu nhạc. "
                "Xuất lại cùng đoạn với gain giảm 3 dB rồi đo chênh lệch RMS.")
    if topic == "Đỉnh nội suy":
        peak, frame, channel = interpolated_peak(report.samples)
        level = db(peak)
        if level is None:
            return "Tệp im lặng. Chưa có đỉnh để so. Kiểm tra đường tín hiệu rồi xuất lại."
        return (f"Đỉnh nội suy 4× {level:.2f} dBFS tại {frame / (4 * report.rate):.4f} s trên kênh {channel+1}. "
                "Đây là ước lượng. Kiểm tra cùng mốc bằng meter true peak sau limiter và đo lại tệp giao.")
    if topic == "Gộp mono":
        info = weakest_mono(report)
        if not info:
            return "Cần ít nhất 0,5 giây stereo đủ mức. Xuất hai kênh có tín hiệu rồi kiểm tra lại."
        start, end = info["window_s"]
        return (f"Từ {start:.3f} đến {end:.3f} s · {describe_mono(info)}. "
                "Mức giảm không chỉ ra nguyên nhân. Tắt từng lớp và so cùng đoạn ở mono và stereo.")
    return answers(report)[topic]
