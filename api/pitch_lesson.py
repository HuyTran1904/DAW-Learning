"""Explain a written exercise only after verifying the relevant lesson."""
from base64 import b64encode
from io import BytesIO

from scipy.io import wavfile

from coach.inversion import RATE, SECONDS
from coach.chord_search import MelodicLine, minor_dominant_key, read_line, recall_line, recalled_minor_key
from coach import minor_cadence
from coach.written_pitch import Example, TRIAD, line_pair, read_example, recall_pitch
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


def _illustrate_line(q: Question, answer: Advice, line: MelodicLine) -> None:
    """Keep the same outer attacks and insert one middle tone in B."""
    first, middle, last = map(_spoken, line.names)
    name = "nốt thêu" if line.returning else "nốt lướt"
    motion = f"quay về {first}" if line.returning else f"đi tiếp tới {last} theo cùng hướng"
    answer.topic = line.topic
    answer.summary = f"{first} – {middle} – {last} · Thử nghe {name}"
    answer.explanation = (f"Từ {first}, giai điệu đi một bậc tới {middle} rồi {motion}. "
                          f"Nếu hai đầu thuộc hợp âm đang giữ còn {middle} ở ngoài hợp âm, "
                          f"{middle} có thể là {name}.")
    if q.level == "deep":
        spans = [b-a for a, b in zip(line.midi, line.midi[1:])]
        steps = " rồi ".join(f"{'lên' if d > 0 else 'xuống'} {abs(d)} bán âm" for d in spans)
        answer.explanation += f" Trong cách đặt quãng tám của ví dụ, hai bước lần lượt {steps}."
    answer.next_action = f"Nghe A, ngân {middle} vào ô trống rồi nghe B để đối chiếu."
    answer.mix_prompt = f"Chỉ ô giữa thay đổi. Hãy nghe hướng đi ngay sau {middle}."
    editor = "Piano roll của FL Studio" if q.daw == "FL Studio" else "trình sửa nốt MIDI"
    answer.practice = (f"Trong {editor}, đặt ba nốt cách đều. Thử tắt riêng nốt giữa, "
                       "sau đó bật lại và nghe với cùng một hợp âm nền.")
    answer.verify = (f"Đếm ba nhịp đều. Hai nốt ngoài có cùng thời điểm ở cả A và B. "
                     f"Kiểm tra xem sau {middle} bạn có nghe giai điệu {motion} không.")
    answer.reflection = f"Khi bỏ {middle}, bạn còn nghe rõ hai bước liền nhau không?"
    answer.limitations = ["Âm minh họa tổng hợp từ tên nốt, tự chọn quãng tám gần nhất. "
                          "Chưa biết đầy đủ phần đệm và trọng âm nên tên gọi nốt giữa chỉ là một cách hiểu."]
    answer.claims = [Claim(kind="explanation", text=answer.explanation, scope="knowledge",
                           evidence=[answer.sources[0].id])]
    answer.demo_seconds = 3
    answer.clips = []
    for full, signal in enumerate(line_pair(line, RATE)):
        buf = BytesIO()
        wavfile.write(buf, RATE, signal)
        labels = line.labels
        if not full:
            labels[1] = "·"
        answer.clips.append(CoachClip(name="B · Đủ ba nốt" if full else "A · Bỏ nốt giữa",
                                      harmony=labels, wav=b64encode(buf.getvalue()).decode("ascii")))


def illustrate_pitch(q: Question, answer: Advice) -> None:
    if (answer.scope != "knowledge" or len(answer.sources) != 1
            or answer.demo_seconds or answer.missing_inputs or q.context == "ear"):
        return
    if answer.sources[0].id.partition(":")[0] == minor_cadence.SOURCE:
        key = recalled_minor_key(q.previous) if q.question == "ôn kiến thức" else minor_dominant_key(q.question)
        if key:
            _illustrate_cadence(answer, minor_cadence.MinorCadence(key), q.level)
            return
    line = recall_line(q.previous) if q.question == "ôn kiến thức" else read_line(q.question)
    if line and answer.sources[0].id.partition(":")[0] == line.source:
        _illustrate_line(q, answer, line)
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


def _illustrate_cadence(answer: Advice, example: minor_cadence.MinorCadence, level: str) -> None:
    dominant = example.dominant
    key = example.key
    lower, raised = example.spell(7, 10), example.spell(7, 11)
    answer.topic = example.topic
    answer.summary = f"Vì sao dùng {dominant} thay cho {dominant}m trong giọng {_spoken(key)} thứ?"
    answer.explanation = (
        f"Trong {dominant}m, nốt {lower} cách {key} một cung. Đổi {lower} thành {raised} để được "
        f"{dominant}. Giờ chỉ còn nửa cung tới {key}, nên bạn có thể nghe rõ hơn cảm giác muốn trở về {key}m."
    )
    if level == "deep":
        answer.explanation += f" {raised} là âm dẫn. Nâng bậc VII làm hợp âm bậc V chuyển từ thứ sang trưởng."
    answer.next_action = f"Nghe hai lượt. Hát theo {lower} lên {key}, rồi {raised} lên {key}. Chú ý bước nào ngắn hơn."
    answer.verify = (
        f"Trong Piano roll, đặt {dominant}, {lower}, {example.spell(2, 2)} cùng lúc rồi về {key}m. "
        f"Sao chép đoạn đó, nâng riêng {lower} lên một bán âm và nghe lại ở cùng mức âm lượng."
    )
    answer.practice = f"Thử hai cách kết trên cùng một giai điệu trong {key}m. Ghi lại cách bạn muốn dùng và lý do."
    answer.reflection = "Khi nghe lại, cách kết nào khiến bạn chờ hợp âm sau rõ hơn?"
    answer.limitations = [
        "Ví dụ chuyển giọng từ bài học, tổng hợp theo hệ bình quân 12 âm. "
        "Cả hai cách đều có thể phù hợp. Chưa xác định giọng của bản thu."
    ]
    answer.claims = [Claim(kind="explanation", text=answer.explanation, scope="knowledge",
                           evidence=[answer.sources[0].id])]
    answer.mix_prompt = "Nghe lúc chuyển sang hợp âm thứ hai. Chỉ một nốt trong hợp âm đầu thay đổi."
    answer.demo_seconds = minor_cadence.SECONDS
    for major in (False, True):
        buf = BytesIO()
        wavfile.write(buf, RATE, example.render(major))
        chord = dominant if major else dominant + "m"
        answer.clips.append(CoachClip(name=f"{'B' if major else 'A'} · {chord} → {key}m",
                                      wav=b64encode(buf.getvalue()).decode("ascii"),
                                      harmony=[chord, key + "m"]))
