"""Only send a pair when the learner requests it on a documented lesson."""
from base64 import b64encode
from io import BytesIO

from scipy.io import wavfile

from coach.harmony_listening import STUDIES
from coach.mix_examples import LESSONS, RATE, SECONDS, render
from .mix_coach import Advice, CoachClip


def illustrate_mix(answer: Advice, *, requested: bool) -> None:
    if (answer.scope != "knowledge" or len(answer.sources) != 1 or answer.clips
            or answer.observations or answer.missing_inputs or answer.listen_window):
        return
    sid = answer.sources[0].id.partition(":")[0]
    lesson = LESSONS.get(sid)
    if not lesson or answer.topic != "ref-" + sid:
        return
    answer.mix_prompt = lesson.prompt
    if not requested:
        return
    study = STUDIES.get(sid)
    scores = (study.a.labels, study.b.labels) if study else (None, None)
    for label, signal, steps in zip((lesson.first, lesson.second), render(sid), scores, strict=True):
        audio = BytesIO()
        wavfile.write(audio, RATE, signal)
        answer.clips.append(CoachClip(name=label, harmony=steps, wav=b64encode(audio.getvalue()).decode("ascii")))
    answer.mode = "Minh họa trên máy"
    answer.demo_seconds = SECONDS
    # Keep checks for the learner's own recording inside the DAW exercise.
    # The synthesized tones have no sung words for a learner to count.
    answer.practice += " " + answer.verify
    answer.verify = "Đổi thứ tự nghe, thử B trước rồi A. Bạn còn nhận ra cùng một thay đổi không?"
    if study:
        answer.reflection = "Bạn nghe thấy sự thay đổi ở ô nào? Thử hát lại một bè trước khi xem tên nốt."
        answer.limitations.append(
            "Âm tổng hợp trên máy minh họa một cách xếp nốt. Đoạn ngắn chưa đủ xác định giọng hoặc phong cách của cả bài."
        )
        return
    answer.reflection = "Bạn muốn giữ cách xử lý nào cho bài của mình? Vì sao?"
    answer.limitations.append(
        "Âm tổng hợp để nghe một nguyên lý. Ví dụ không dùng thuật toán của plugin hay bản thu của bạn."
    )
