"""Evidence-grounded coaching cards and an optional local question selector."""
from dataclasses import dataclass
from http.client import HTTPConnection, HTTPException
import json
from typing import Protocol
import socket
from select import select
from time import monotonic
from threading import Event, Lock

from .audio import Report
from .feedback import INSUFFICIENT_EVIDENCE, level_check, loudness_note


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
    skill: str


def lesson_for(report: Report) -> Lesson:
    if report.peak == 0:
        return Lesson("Đường đi tín hiệu", "Các mẫu giải mã đều bằng 0.",
                      "Track có thể bị mute hoặc vùng export không chứa phần thu.",
                      "Cần có tín hiệu để đánh giá mức thu và phổ tần.",
                      "Phát đoạn thu và kiểm tra meter từ track đến master.",
                      "Xuất riêng một câu nghe rõ trong DAW.",
                      "Mở lại bản xuất, nghe câu vừa chọn và kiểm tra peak khác 0.",
                      ("Meter nào đầu tiên ngừng phản ứng?", "Vùng export có chứa câu vừa nghe không?"), "signal_flow")
    if report.rail_hits:
        return Lesson("Gain staging", "Mẫu giải mã có chạm hoặc vượt toàn thang.",
                      "Đỉnh có thể xuất hiện khi thu, khi cộng track hoặc khi mã hóa.",
                      "Đỉnh sát giới hạn cần được nghe kiểm tra ở đoạn lớn.",
                      "Đối chiếu meter đầu vào, track và master trước khi đổi gain.",
                      "Xuất lại đoạn lớn nhất sau khi chỉnh một tầng gain; dùng WAV để kiểm tra nguồn.",
                      "So số mẫu chạm ngưỡng rồi cân mức nghe hai bản trước khi chọn.",
                      ("Tầng gain nào xuất hiện đỉnh đầu tiên?", "Khi cân mức nghe, bạn có còn nghe tiếng vỡ không?"), "gain_staging")
    return Lesson("Cân bằng âm lượng", "Không thấy mẫu giải mã chạm toàn thang.",
                  "Mức fader và độ mạnh khi biểu diễn đều có thể góp phần vào mức đo.",
                  "Cùng một bản phối có thể nghe khác khi mức phát thay đổi.",
                  "Giữ nguyên processing và chỉ thay đổi gain đầu ra.",
                  "Xuất phiên bản thứ hai với gain giảm 6 dB.",
                  "Lưu hai phiên bản và kiểm tra chênh lệch RMS có gần −6 dB không.",
                  ("Peak và RMS thay đổi thế nào khi chỉ đổi gain?", "Bạn còn thích bản nào hơn sau khi cân mức nghe?"), "level_balance")


def measurements(report: Report) -> dict:
    return {"format": report.container, "sample_peak_fs": report.peak, "rms_fs": report.rms,
            "full_scale_samples": report.rail_hits, "integrated_lufs": report.lufs}


UNSUPPORTED_TOPIC = "__unsupported__"


class QuestionProvider(Protocol):
    def choose(self, model: str, evidence: dict, lesson: Lesson) -> str: ...
    def route(self, model: str, question: str, evidence: dict, topics: list[str]) -> str | None: ...


class LocalOllama:
    def __init__(self, *, cpu_only: bool = False) -> None:
        self.cpu_only = cpu_only
        self.placement = ""
        self.timings: list[dict[str,int]] = []
        self._guard = Lock()
        self._cancelled = Event()
        self._active: HTTPConnection | None = None

    @property
    def cancelled(self) -> bool:
        return self._cancelled.is_set()

    def cancel(self) -> None:
        self._cancelled.set()
        with self._guard:
            sock = self._active.sock if self._active else None
        if sock is not None:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass  # The worker already closed the loopback connection.

    def _post(self, path: str, body: dict) -> dict:
        if path != "/api/chat":
            return self._request(path, body)
        from .runtime40 import CONTEXT_TOKENS, SEED
        options = {"seed":SEED, **body.get("options", {}), "num_ctx":CONTEXT_TOKENS}
        if self.cpu_only:
            options["num_gpu"] = 0
        packet = {**body,"options":options}
        if str(body.get("model","")).startswith("qwen3:8b"):
            packet["think"]=False
        result=self._request(path,packet)
        if result.get("model",body.get("model")) != body.get("model"):
            raise ValueError("Sai mô hình")
        self.timings.append({k:result.get(k,0) for k in
                             ("total_duration","load_duration","prompt_eval_duration","eval_duration","eval_count")})
        if result.get("model"):
            try:
                for row in self._request("/api/ps")["models"]:
                    if row["name"]==body["model"] and row["size"]>0:
                        share=row["size_vram"]/row["size"]
                        if 0<=share<=1:
                            self.placement=f"GPU {share:.0%} · CPU {1-share:.0%} bộ nhớ mô hình"
            except (OSError, HTTPException, KeyError, TypeError, ValueError):
                pass
        return result

    def installed(self) -> list[str]:
        """Discover model names only. Check actual local weights again before inference."""
        try:
            rows = self._request("/api/tags").get("models")
            if not isinstance(rows, list):
                raise ValueError("Không đọc được danh sách mô hình.")
            names = set()
            for row in rows:
                if not isinstance(row, dict):
                    raise ValueError("Mục mô hình không hợp lệ.")
                name = row.get("name")
                if (isinstance(name, str) and 0 < len(name) <= 150 and not any(c.isspace() for c in name)
                        and "cloud" not in name.lower() and not row.get("remote_model") and not row.get("remote_host")):
                    names.add(name)
            return sorted(names)
        except (OSError, HTTPException, json.JSONDecodeError, UnicodeError) as exc:
            raise ValueError("Không đọc được danh sách Ollama tại 127.0.0.1. Kiểm tra ứng dụng Ollama.") from exc

    def _request(self, path: str, body: dict | None = None) -> dict:
        with self._guard:
            if self.cancelled:
                raise InterruptedError("Đã hủy yêu cầu.")
            if self._active is not None:
                raise ValueError("Một yêu cầu đang chạy.")
            conn = HTTPConnection("127.0.0.1", 11434, timeout=90 if path == "/api/chat" else 10)
            self._active = conn
        try:
            if body is None:
                conn.request("GET", path)
            else:
                conn.request("POST", path, json.dumps(body).encode(), {"Content-Type": "application/json"})
            # Windows may leave a blocking recv waiting after a local shutdown.
            # Wait for headers interruptibly while the non-streaming model generates.
            if path == "/api/chat" and isinstance(conn.sock, socket.socket):
                deadline = monotonic() + 90
                while not self.cancelled and not select([conn.sock], [], [], .1)[0]:
                    if monotonic() >= deadline:
                        raise TimeoutError("Ollama chưa trả lời.")
            if self.cancelled:
                raise InterruptedError("Đã hủy yêu cầu.")
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError("Ollama chưa sẵn sàng hoặc chưa có model đã chọn.")
            payload = response.read(2_000_001)
            if len(payload) > 2_000_000:
                raise ValueError("Phản hồi Ollama vượt giới hạn dung lượng.")
            data = json.loads(payload)
            if not isinstance(data, dict):
                raise ValueError("Phản hồi Ollama không hợp lệ.")
            return data
        finally:
            with self._guard:
                self._active = None
            conn.close()

    def _require_local(self, model: str) -> None:
        if not model or "cloud" in model.lower() or any(c.isspace() for c in model):
            raise ValueError("Hãy chọn tên mô hình cục bộ.")
        info = self._post("/api/show", {"model": model})
        if info.get("remote_model") or info.get("remote_host") or not info.get("model_info"):
            raise ValueError("Hãy chọn model có trọng số cài trên máy.")

    def choose(self, model: str, evidence: dict, lesson: Lesson) -> str:
        try:
            self._require_local(model)
            prompt = json.dumps({"measurements": evidence, "lesson": lesson.title,
                                 "questions": lesson.questions}, ensure_ascii=False)
            schema = {"type":"object","properties":{"index":{"type":"integer","enum":[0,1]}},"required":["index"]}
            reply = self._post("/api/chat", {"model": model, "stream": False, "format": schema,
                "options":{"temperature":0,"num_predict":64},
                "messages": [{"role": "system", "content": 'Select a reflection question using the evidence. Return {"index":0} or {"index":1}.'},
                             {"role": "user", "content": prompt}]})
            index = json.loads(reply["message"]["content"])["index"]
            if type(index) is not int or index not in (0, 1):
                raise ValueError("Model chưa chọn được câu hỏi hợp lệ.")
            return lesson.questions[index]
        except TimeoutError as exc:
            raise ValueError("Ollama phản hồi quá chậm. Thử chế độ CPU hoặc dùng giải thích offline.") from exc
        except (OSError, HTTPException, KeyError, TypeError, json.JSONDecodeError, UnicodeError) as exc:
            raise ValueError("Không nhận được lựa chọn hợp lệ từ Ollama trên máy.") from exc

    def route(self, model: str, question: str, evidence: dict, topics: list[str]) -> str | None:
        """A local model may select evidence, never author measurement values."""
        try:
            self._require_local(model)
            payload = {"question":question, "measurements":evidence, "topics":topics}
            schema = {"type":"object","properties":{"topic":{"type":"string","enum":[*topics, UNSUPPORTED_TOPIC]}},"required":["topic"]}
            reply = self._post("/api/chat", {"model":model, "stream":False, "format":schema,
                "options":{"temperature":0,"num_predict":100},"messages":[
                {"role":"system","content":f"Select an exact listed topic only when it answers the question with available evidence. For unsupported requests, such as identifying chords or judging a performance, return {UNSUPPORTED_TOPIC}. Respond with JSON key topic."},
                {"role":"user","content":json.dumps(payload,ensure_ascii=False)}]})
            topic = json.loads(reply["message"]["content"])["topic"]
            if topic == UNSUPPORTED_TOPIC:
                return None
            if topic not in topics:
                raise ValueError("Model chưa chọn được chủ đề có bằng chứng.")
            return topic
        except TimeoutError as exc:
            raise ValueError("Ollama phản hồi quá chậm. Thử chế độ CPU hoặc dùng giải thích offline.") from exc
        except (OSError, HTTPException, KeyError, TypeError, json.JSONDecodeError, UnicodeError) as exc:
            raise ValueError("Không đọc được phản hồi từ Ollama.") from exc


def answers(report: Report) -> dict[str,str]:
    lesson = lesson_for(report)
    level = level_check(report)
    bands = [(name,value) for name,value in report.bands.items() if value is not None]
    dominant = max((band for band in bands if band[1] > 0), key=lambda band: band[1], default=None)
    return {
        "Peak và clipping": " ".join((level.evidence, level.limitation, level.action)),
        "Loudness": loudness_note(report),
        "Phân bố phổ": (f"Dải {dominant[0]} chiếm {dominant[1]:.1f}% tổng năng lượng. "
                        "Tỷ lệ cả đoạn không cho biết hai track có che nhau. Thử mute từng stem rồi nghe trong bản phối." if dominant else
                        f"{INSUFFICIENT_EVIDENCE} phân bố năng lượng trong các dải hiển thị."),
        "Bài tập và kiểm chứng": lesson.exercise + " " + lesson.verify,
        "Giới hạn phép đo": "Các số đo mô tả file đã giải mã. Khả năng truyền cảm, chất lượng sáng tác và kỹ thuật thanh nhạc cần người nghe đánh giá.",
    }
