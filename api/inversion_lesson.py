"""Present notation practice separately from measurements on the learner's file."""
from base64 import b64encode
from io import BytesIO

from scipy.io import wavfile

from coach.inversion import RATE, SECONDS, Inversion, examples, example_key, recall_examples
from .mix_coach import Advice, Claim, CoachClip, Question

SOURCE = "mt-invertedtriads"


def _clip(chord: Inversion) -> CoachClip:
    buf = BytesIO()
    # Preserve float samples without the clock-dependent PEAK metadata.
    wavfile.write(buf, RATE, chord.render())
    name = chord.triad+" · Thế gốc" if chord.bass==chord.root else chord.symbol+" · Bass "+chord.bass
    return CoachClip(name=name, wav=b64encode(buf.getvalue()).decode("ascii"))


def illustrate(q: Question, answer: Advice) -> None:
    if (answer.scope!="knowledge" or len(answer.sources)!=1
            or answer.sources[0].id.split(":",1)[0]!=SOURCE or answer.missing_inputs):
        return
    chords = (recall_examples(q.previous) if q.question=="ôn kiến thức" else examples(q.question))
    if len(chords)<2:
        return
    first = chords[0]
    answer.topic = example_key(chords)
    names = " và ".join(c.symbol for c in chords[1:])
    answer.summary = f"Nghe nốt trầm của {names} so với {first.triad} thế gốc"
    answer.explanation = f"Âm gốc vẫn là {first.root}. "+" ".join(c.describe() for c in chords[1:])
    if q.level=="deep":
        answer.explanation += " Ở cả hai thế đảo, vị trí các bè phía trên có thể thay đổi mà không đổi tên thế đảo."
    answer.clips = [_clip(c) for c in chords]
    answer.demo_seconds = SECONDS
    answer.next_action = "Nghe thế gốc rồi chuyển sang "+names+". Đầu mỗi lượt chỉ có bass, sau đó ba nốt phía trên cùng vang."
    answer.verify = "Quay về đầu từng lượt. Hát lại nốt trầm trước khi nghe cả hợp âm, rồi đối chiếu với chữ sau dấu /."
    answer.limitations.append("Âm tổng hợp từ ký hiệu. Chỉ đổi nốt trầm, giữ nguyên ba nốt trên. Chưa phân tích bản thu của bạn.")
    answer.claims = [Claim(kind="explanation", text=answer.explanation, scope="knowledge",
                           evidence=[answer.sources[0].id])]
