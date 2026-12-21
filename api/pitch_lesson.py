"""Explain a written exercise only after verifying the relevant lesson."""
from base64 import b64encode
from io import BytesIO

from scipy.io import wavfile

from coach.inversion import RATE, SECONDS
from coach.written_pitch import Example, TRIAD, read_example, recall_pitch
from .mix_coach import Advice, Claim, CoachClip, Question


_FIXED_DO = dict(zip("CDEFGAB", ("Đô", "Rê", "Mi", "Fa", "Sol", "La", "Si"), strict=True))


def _spoken(note: str) -> str:
    accidental = {"": "", "b": " giáng", "#": " thăng"}[note[1:]]
    return _FIXED_DO[note[0]] + accidental


def _clip(example: Example, together: bool) -> CoachClip:
    buf = BytesIO()
    # Preserve float samples without the clock-dependent PEAK metadata.
    wavfile.write(buf, RATE, example.render(together))
    return CoachClip(name="Cùng lúc" if together else "Từng nốt",
                     wav=b64encode(buf.getvalue()).decode("ascii"))


def illustrate_pitch(q: Question, answer: Advice) -> None:
    if (answer.scope != "knowledge" or len(answer.sources) != 1
            or answer.demo_seconds or answer.missing_inputs or q.context == "ear"):
        return
    example = recall_pitch(q.previous) if q.question == "ôn kiến thức" else read_example(q.question)
    if not example or answer.sources[0].id.split(":", 1)[0] != example.source:
        return
    notes = " – ".join(example.names)
    answer.topic = example.key
    spoken = " – ".join(_spoken(note) for note in example.names)
    answer.summary = f"{spoken} ({notes}) · {example.label}"
    if example.source == TRIAD:
        first, middle, last = example.names
        a, b = example.offsets[1:]
        answer.explanation = (f"Đây là hợp âm {example.label} ở thế gốc. Từ {first} lên {middle} có {a} bán âm, "
                              f"từ {middle} lên {last} có {b-a} bán âm.")
        answer.next_action = f"Nghe ba nốt lần lượt. Hát riêng {middle} rồi thử tìm lại nốt đó khi cả ba cùng vang."
        answer.verify = f"Trên đàn, đi từ {first} lên {a} phím liền kề rồi đi tiếp {b-a} phím. Tính cả phím đen."
        answer.practice = "Đổi nốt giữa đi một bán âm, giữ hai nốt ngoài. Nghe lại và đếm hai khoảng một lần nữa."
        answer.reflection = "Bạn còn hát được nốt giữa khi nghe cả hợp âm không?"
    else:
        first, last = example.names
        size = abs(example.offsets[1])
        direction = "xuống" if example.offsets[1] < 0 else "lên"
        tones = f"{size / 2:g}".replace(".", ",")
        answer.explanation = (f"Từ {first} đi {direction} {last} là {example.label}, rộng {size} bán âm "
                              f"({tones} cung). Đếm tên nốt gồm cả hai đầu để biết số quãng.")
        answer.next_action = f"Nghe lần lượt, dừng rồi hát {last} từ {first}. Phát hai nốt cùng lúc để đối chiếu."
        answer.verify = f"Bắt đầu ở {first}, bước {direction} {size} lần sang phím liền kề, kể cả phím đen. Bạn sẽ tới {last}."
        answer.practice = "Chọn một nốt đầu khác. Đi cùng số bước trên đàn rồi hát lại khoảng vừa nghe."
        answer.reflection = "Khi đổi nốt đầu, bạn giữ được khoảng cách bằng tai không?"
        if q.level == "deep":
            answer.explanation += " Các nốt cùng phím nhưng viết khác tên có thể cho tên quãng khác nhau."
    answer.limitations = ["Ví dụ tổng hợp từ ký hiệu, trong một quãng tám theo hệ bình quân 12 âm. "
                          "Chưa xác định giọng hoặc cao độ trong bản thu."]
    answer.demo_seconds = SECONDS
    answer.clips = [_clip(example, together) for together in (False, True)]
    answer.claims = [Claim(kind="explanation", text=answer.explanation, scope="knowledge",
                           evidence=[answer.sources[0].id])]
