"""Link a learner's two-frequency experiment to the checked acoustics source."""
from base64 import b64encode
from io import BytesIO

from scipy.io import wavfile

from coach.interference import RATE, SECONDS, SOURCE, read_pair, recall_pair
from .mix_coach import Advice, Claim, CoachClip, Question


def _number(tenths: int) -> str:
    return f"{tenths / 10:g}".replace(".", ",")


def illustrate_interference(q: Question, answer: Advice) -> None:
    if (q.context != "studio" or answer.scope != "knowledge" or answer.demo_seconds
            or answer.observations or answer.missing_inputs or answer.listen_window
            or len(answer.sources) != 1 or not answer.sources[0].id.startswith(SOURCE + ":")):
        return
    pair = recall_pair(q.previous) if q.question == "ôn kiến thức" else read_pair(q.question)
    if pair is None:
        return
    low, high = _number(pair.low), _number(pair.high)
    gap = _number(pair.high - pair.low)
    interval_ms = round(10000 / (pair.high - pair.low))
    answer.topic = pair.key
    answer.summary = f"Hai âm {low} và {high} Hz tạo {gap} nhịp phồng mỗi giây."
    if pair.high - pair.low < 10:
        seconds = f"{interval_ms / 1000:.2f}".rstrip("0").rstrip(".").replace(".", ",")
        answer.summary = f"Phát chung {low} và {high} Hz, âm phồng lên một lần sau khoảng {seconds} giây."
    answer.explanation = (
        f"Lấy tần số cao trừ tần số thấp. {high} − {low} = {gap} Hz. "
        "Ở A chỉ có một âm. Ở B hai sóng lúc cộng mạnh, lúc gần triệt tiêu nhau."
    )
    if q.level == "deep":
        answer.explanation += " Khi độ lệch pha tăng trọn một vòng, hai sóng lại cùng pha và mức âm đạt đỉnh."
    answer.next_action = "Để âm lượng nhỏ, chọn tốc độ 1×. Nghe A trước, rồi gõ theo những lần âm B phồng lên."
    answer.mix_prompt = f"So A với B. Khoảng giữa hai lần phồng liên tiếp ở B xấp xỉ {interval_ms} ms."
    answer.verify = f"Bật lặp. Chuyển từ B sang A để chỉ nghe âm {low} Hz. Nhịp phồng có còn không?"
    answer.practice = (
        f"Trên máy, tạo riêng hai sóng sin {low} Hz và {high} Hz cùng mức. "
        "Phát chúng cùng lúc trên một kênh rồi so khoảng giữa hai đỉnh của đường bao với kết quả trên."
    )
    answer.reflection = "Nếu thu hẹp khoảng cách tần số, các lần phồng sẽ gần nhau hơn hay xa nhau hơn?"
    answer.limitations = [
        "Minh họa bằng hai sóng sin ổn định ở giữa trường âm. Tần số lấy từ câu hỏi, chưa đo bản thu. "
        "Màu âm và họa âm của nhạc cụ thật có thể làm nhịp phồng khó tách hơn."
    ]
    answer.demo_seconds = SECONDS
    names = (f"A · {low} Hz", f"B · {low} và {high} Hz")
    for label, signal in zip(names, pair.render(), strict=True):
        wav = BytesIO()
        wavfile.write(wav, RATE, signal)
        answer.clips.append(CoachClip(name=label, wav=b64encode(wav.getvalue()).decode("ascii")))
    answer.claims = [
        Claim(kind=kind, text=text, scope="knowledge", evidence=[answer.sources[0].id])
        for kind, text in (("explanation", answer.explanation), ("verification", answer.verify))
    ]
