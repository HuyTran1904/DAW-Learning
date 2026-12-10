"""Evidence-grounded coaching cards and an optional local question selector."""
from dataclasses import dataclass
from http.client import HTTPConnection, HTTPException
import json
from typing import Protocol

from .audio import Report


@dataclass(frozen=True)
class Lesson:
    title: str
    observation: str
    cause: str
    importance: str
    fix: str
    exercise: str
    verify: str
    questions: tuple[str, str]


def lesson_for(report: Report) -> Lesson:
    if report.peak == 0:
        return Lesson("Đường đi tín hiệu", "Các mẫu giải mã đều bằng 0.",
                      "Track có thể bị mute hoặc vùng export không chứa phần thu.",
                      "Cần có tín hiệu để đánh giá mức thu và phổ tần.",
                      "Phát đoạn thu và kiểm tra meter từ track đến master.",
                      "Xuất riêng một câu nghe rõ trong DAW.",
                      "Mở lại bản xuất, nghe câu vừa chọn và kiểm tra peak khác 0.",
                      ("Meter nào đầu tiên ngừng phản ứng?", "Vùng export có chứa câu vừa nghe không?"))
    if report.rail_hits:
        return Lesson("Gain staging", "Mẫu giải mã có chạm hoặc vượt toàn thang.",
                      "Đỉnh có thể xuất hiện khi thu, khi cộng track hoặc khi mã hóa.",
                      "Đỉnh sát giới hạn cần được nghe kiểm tra ở đoạn lớn.",
                      "Đối chiếu meter đầu vào, track và master trước khi đổi gain.",
                      "Xuất lại đoạn lớn nhất sau khi chỉnh một tầng gain; dùng WAV để kiểm tra nguồn.",
                      "So số mẫu chạm ngưỡng rồi cân mức nghe hai bản trước khi chọn.",
                      ("Tầng gain nào xuất hiện đỉnh đầu tiên?", "Khi cân mức nghe, bạn có còn nghe tiếng vỡ không?"))
    return Lesson("Cân bằng âm lượng", "Không thấy mẫu giải mã chạm toàn thang.",
                  "Mức fader và độ mạnh khi biểu diễn đều có thể góp phần vào mức đo.",
                  "Cùng một bản phối có thể nghe khác khi mức phát thay đổi.",
                  "Giữ nguyên processing và chỉ thay đổi gain đầu ra.",
                  "Xuất phiên bản thứ hai với gain giảm 6 dB.",
                  "Lưu hai phiên bản và kiểm tra chênh lệch RMS có gần −6 dB không.",
                  ("Peak và RMS thay đổi thế nào khi chỉ đổi gain?", "Bạn còn thích bản nào hơn sau khi cân mức nghe?"))


def measurements(report: Report) -> dict:
    return {"format": report.container, "sample_peak_fs": report.peak, "rms_fs": report.rms,
            "full_scale_samples": report.rail_hits, "integrated_lufs": report.lufs}


class QuestionProvider(Protocol):
    def choose(self, model: str, evidence: dict, lesson: Lesson) -> str: ...


class LocalOllama:
    def _post(self, path: str, body: dict) -> dict:
        conn = HTTPConnection("127.0.0.1", 11434, timeout=30)
        try:
            conn.request("POST", path, json.dumps(body).encode(), {"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError("Ollama chưa sẵn sàng hoặc chưa có model đã chọn.")
            data = json.loads(response.read(2_000_000))
            if not isinstance(data, dict):
                raise ValueError("Phản hồi Ollama không hợp lệ.")
            return data
        finally:
            conn.close()

    def choose(self, model: str, evidence: dict, lesson: Lesson) -> str:
        try:
            info = self._post("/api/show", {"model": model})
            if info.get("remote_model") or info.get("remote_host") or "cloud" in model.lower() or not info.get("model_info"):
                raise ValueError("Hãy chọn model có trọng số cài trên máy.")
            prompt = json.dumps({"measurements": evidence, "lesson": lesson.title,
                                 "questions": lesson.questions}, ensure_ascii=False)
            reply = self._post("/api/chat", {"model": model, "stream": False, "format": "json",
                "messages": [{"role": "system", "content": 'Select a reflection question using the evidence. Return {"index":0} or {"index":1}.'},
                             {"role": "user", "content": prompt}]})
            index = json.loads(reply["message"]["content"])["index"]
            if type(index) is not int or index not in (0, 1):
                raise ValueError("Model chưa chọn được câu hỏi hợp lệ.")
            return lesson.questions[index]
        except (OSError, HTTPException, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise ValueError("Không nhận được lựa chọn hợp lệ từ Ollama trên máy.") from exc
