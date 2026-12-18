"""Deterministic listening trials, indexed separately in each domain."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path

import numpy as np
import soundfile as sf

from .history import database
from .ear_practice import EXERCISES
from .ear_mixing import FREQUENCIES, MIXING_EXERCISES, frequency_focus, mono_stereo
from .weekly import LOCAL_ZONE, utc_start


TEMPOS = (90, 150, 120, 105, 135, 115, 125)
CHOICES = {
    "Cao độ": ("Nốt sau thấp hơn", "Nốt sau cao hơn"),
    "Hòa âm": ("Hợp âm thứ", "Hợp âm trưởng"),
    "Tiết tấu": ("Chuỗi sau chậm hơn", "Chuỗi sau nhanh hơn"),
    "Cân bằng âm sắc": ("Đoạn sau ít âm trầm hơn", "Đoạn sau nhiều âm trầm hơn"),
    "Nhận diện quãng": ("Quãng tám đúng", "Quãng năm đúng", "Quãng ba trưởng", "Quãng hai trưởng",
                         "Quãng bốn đúng", "Quãng ba thứ"),
    "Thế đảo hợp âm": ("Thế gốc", "Thế đảo một", "Thế đảo hai"),
    "Bass và phách": ("Bass đi trước click", "Bass đi sau click"),
    "Swing": ("Nốt chen giữa đến sớm hơn", "Nốt chen giữa đến muộn hơn"),
    "Tương phản động": ("Mạnh và nhẹ gần mức nhau hơn", "Mạnh và nhẹ chênh nhau nhiều hơn"),
    "Đuôi delay": ("Tiếng vọng tắt nhanh hơn", "Tiếng vọng ngân lâu hơn"),
    "Vị trí stereo": ("Âm lệch trái", "Âm lệch phải"),
    "Attack của compressor": ("Attack ngắn hơn", "Attack dài hơn"),
    "Release của compressor": ("Release ngắn hơn", "Release dài hơn"),
    "EQ dải giữa": ("Dải giữa bị giảm", "Dải giữa được tăng"),
    "Saturation": ("Drive thấp hơn", "Drive cao hơn"),
    "Đuôi reverb": ("Đuôi ngắn hơn", "Đuôi dài hơn"),
    "Độ lệch cao độ": ("B thấp hơn A", "B trùng A", "B cao hơn A"),
    "Hợp âm bảy": ("Trưởng bảy lớn (maj7)", "Bảy át (7)", "Thứ bảy (m7)", "Bán giảm (m7♭5)"),
    "Chuyển hợp âm sau V7": ("V7 về I (trưởng)", "V7 sang vi (thứ)"),
    "Xác định BPM": tuple(f"{bpm} BPM" for bpm in TEMPOS),
    "Chia phách": ("Chia đôi", "Chia ba", "Chia tư", "Chia sáu"),
    "Nhấn lệch phách": ("Nhấn trùng phách", "Nhấn giữa hai phách"),
    "Nhận diện tần số": tuple(f"{hz} Hz" for hz in FREQUENCIES),
    "Mono và stereo": ("A là mono", "B là mono"),
    **{name: exercise.choices for name, exercise in EXERCISES.items()},
}
# Seed IDs and choice positions also identify exercises in saved histories.
@dataclass(frozen=True)
class Topic:
    seed: int
    lesson: str


TOPICS = {"Cao độ": Topic(0, "keys"), "Hòa âm": Topic(1, "piano_triads"),
          "Tiết tấu": Topic(2, "pulse"), "Cân bằng âm sắc": Topic(3, "eq"),
          "Nhận diện quãng": Topic(4, "keys"), "Thế đảo hợp âm": Topic(5, "voice_leading"),
          "Bass và phách": Topic(6, "groove"), "Swing": Topic(7, "groove"),
          "Tương phản động": Topic(8, "compression"), "Đuôi delay": Topic(9, "space"),
          "Vị trí stereo": Topic(10, "space"), "Attack của compressor": Topic(11, "compression"),
          "Release của compressor": Topic(12, "compression"), "EQ dải giữa": Topic(13, "eq"),
          "Saturation": Topic(14, "bus_mix"), "Đuôi reverb": Topic(15, "space"),
          "Độ lệch cao độ": Topic(16, "keys"), "Hợp âm bảy": Topic(17, "sevenths"),
          "Chuyển hợp âm sau V7": Topic(18, "sevenths"),
          "Xác định BPM": Topic(19, "pulse"), "Chia phách": Topic(20, "pulse"),
          "Nhấn lệch phách": Topic(21, "groove"),
          "Nhận diện tần số": Topic(22, "spectrum"), "Mono và stereo": Topic(23, "bus_mix")}
TOPICS.update({name: Topic(exercise.seed, exercise.lesson) for name, exercise in EXERCISES.items()})
INTERVALS = (12, 7, 4, 2, 5, 3)
CLIP_SECONDS = 2


def trial_choices(topic: str, level: int) -> tuple[str, ...]:
    if level not in (0, 1, 2):
        raise ValueError("Mức luyện tai cần từ 1 đến 3.")
    if topic in ("Nhận diện quãng", "Nhận diện tần số"):
        return CHOICES[topic][:(3, 5, 6)[level]]
    if topic in ("Hợp âm bảy", "Chia phách", "Phân loại hợp âm ba", "Dạng sóng synth"):
        return CHOICES[topic][:2+level]
    if topic in ("Màu bậc chín", "Phân biệt add9 và maj9"):
        return CHOICES[topic][:2 if level == 0 else 3]
    if topic == "Xác định BPM":
        return CHOICES[topic][:3+2*level]
    if topic == "Thế đảo hợp âm" and level == 0:
        return CHOICES[topic][:2]
    return CHOICES[topic]


SCHEMA = """CREATE TABLE IF NOT EXISTS ear_attempts (
    topic TEXT NOT NULL, trial INTEGER NOT NULL, level INTEGER NOT NULL,
    answer INTEGER NOT NULL, correct INTEGER NOT NULL, saved TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY(topic, trial))"""


@dataclass(frozen=True)
class Trial:
    audio: bytes
    correct: int
    explanation: str

    def wav_pair(self, *, mono: bool = False) -> tuple[bytes, bytes]:
        """Return the exact PCM16 halves heard in the sequential player."""
        with sf.SoundFile(BytesIO(self.audio)) as sequence:
            count = CLIP_SECONDS * sequence.samplerate
            def read_clip(start: int) -> bytes:
                sequence.seek(start)
                buf = BytesIO()
                frames = sequence.read(count, dtype="int16")
                if mono and frames.ndim == 2:
                    frames = np.rint(frames.mean(axis=1)).astype("int16")
                sf.write(buf, frames, sequence.samplerate,
                         format="WAV", subtype="PCM_16")
                return buf.getvalue()
            return read_clip(0), read_clip(len(sequence)-count)


def _pulse_train(rate: int, length: int, starts: np.ndarray, hz: float, duration: float) -> np.ndarray:
    t = np.arange(round(duration * rate)) / rate
    pulse = np.sin(2*np.pi*hz*t) * np.sin(np.pi*t/duration)**2
    result = np.zeros(length)
    for start in starts:
        pos = round(float(start)*rate)
        result[pos:pos+len(pulse)] += pulse
    return result


def make_trial(topic: str, index: int, level: int) -> Trial:
    return _render_trial(topic, index, level, None)


def contrast_example(topic: str, index: int, level: int, selected: int) -> Trial:
    """Recreate the option the learner chose, using the original question's random draws."""
    if selected not in range(len(trial_choices(topic, level))):
        raise ValueError("Đáp án ngoài mức luyện.")
    return _render_trial(topic, index, level, selected)


def _render_trial(topic: str, index: int, level: int, override: int | None) -> Trial:
    rng = np.random.default_rng([TOPICS[topic].seed, index, level])
    correct = int(rng.integers(len(trial_choices(topic, level))))
    if override is not None:
        correct = override
    direction = 2 * correct - 1
    root = float(rng.choice([196, 220, 247, 262, 294]))
    rate = 16000
    t = np.arange(rate * CLIP_SECONDS) / rate
    envelope = np.minimum(1, np.minimum(t, 2-t) * 50)

    def tone(frequency: float) -> np.ndarray:
        return np.sin(2*np.pi*frequency*t)

    def chord(offsets: tuple[int, ...]) -> np.ndarray:
        return np.sum([tone(root * 2**(n/12)) for n in offsets], axis=0)

    if topic == "Cao độ":
        interval = (7, 3, 1)[level]
        first, second = tone(root), tone(root * 2 ** (direction * interval / 12))
        explanation = f"Nốt thứ hai cách nốt đầu {interval} bán âm. Hát lại hai nốt theo thứ tự."
    elif topic == "Hòa âm":
        third = 3 + correct
        first = tone(root)
        second = first + tone(root * 2 ** (third/12)) + tone(root * 2 ** (7/12))
        explanation = f"Nghe nốt gốc rồi hợp âm. Nốt bậc ba cách gốc {third} bán âm. Vẽ lại ba nốt trong Piano roll để đối chiếu."
    elif topic == "Tiết tấu":
        tempo = int(rng.integers(90, 111))
        revised = tempo + direction * (24, 12, 5)[level]
        first = tone(480) * np.exp(-50 * (t % (60/tempo)))
        second = tone(480) * np.exp(-50 * (t % (60/revised)))
        explanation = f"Tempo đổi từ {tempo} sang {revised} BPM. Gõ theo mỗi chuỗi và so khoảng cách giữa hai phách."
    elif topic == "Nhận diện quãng":
        distance = INTERVALS[correct]
        sign = -1 if level == 2 and rng.integers(2) else 1
        first, second = tone(root), tone(root * 2 ** (sign*distance/12))
        motion = "cao hơn" if sign == 1 else "thấp hơn"
        explanation = (f"Nốt B {motion} A {distance} bán âm. Hát lại hai nốt, sau đó vẽ nốt B "
                       f"cách nốt A {distance} ô bán âm trong Piano roll và so lại.")
    elif topic == "Thế đảo hợp âm":
        third = 3 if level == 2 and rng.integers(2) else 4
        positions = ((0, third, 7), (third, 7, 12), (7, 12, third+12))
        target = positions[correct]
        first = tone(root) if level < 2 else sum(tone(root*2**(n/12)) for n in target)
        second = sum(tone(root*2**(n/12)) for n in target)
        bass = ("gốc", "bậc ba", "bậc năm")[correct]
        explanation = (f"Hợp âm {'trưởng' if third == 4 else 'thứ'} có âm {bass} ở bè trầm. "
                       f"Từ gốc {root:g} Hz, ba nốt từ thấp lên cao cách gốc {target[0]}, {target[1]}, "
                       f"{target[2]} bán âm. Hát nốt trầm rồi đối chiếu từng nốt trên bàn phím.")
    elif topic == "Bass và phách":
        tempo = int(rng.integers(114, 141))
        beats = .2 + (60/tempo)*np.arange(4)
        shift = direction * (.09, .055, .025)[level]
        clicks = _pulse_train(rate, len(t), beats, 1500, .025)
        first = clicks + _pulse_train(rate, len(t), beats, root/2, .08)
        second = clicks + _pulse_train(rate, len(t), beats+shift, root/2, .08)
        side = "sau" if correct else "trước"
        explanation = (f"Click giữ nguyên {tempo} BPM. Trong B, bass bắt đầu {side} click {abs(shift)*1000:.0f} ms. "
                       "Gõ theo tiếng click cao rồi hát theo điểm vào của bass. Trong Piano roll, dịch riêng nốt bass để đối chiếu.")
    elif topic == "Swing":
        tempo = int(rng.integers(120, 145))
        period = 60/tempo
        beats = .1 + period*np.arange(4)
        first_ratio = .60
        second_ratio = first_ratio + direction * (.12, .08, .04)[level]
        clicks = _pulse_train(rate, len(t), beats, 700, .04)
        first = clicks + _pulse_train(rate, len(t), beats+period*first_ratio, 1800, .025)
        second = clicks + _pulse_train(rate, len(t), beats+period*second_ratio, 1800, .025)
        explanation = (f"Phách chính giữ nguyên {tempo} BPM. Nốt cao nằm ở {first_ratio:.0%} khoảng giữa hai phách trong A "
                       f"và {second_ratio:.0%} trong B. Giữ chân ở phách chính rồi gõ tay theo nốt cao.")
    elif topic == "Độ lệch cao độ":
        cents = (correct - 1) * (50, 25, 10)[level]
        target = root * 2**(cents/1200)
        first, second = tone(root), tone(target)
        explanation = (f"A ở {root:g} Hz, B ở {target:.2f} Hz. B lệch {cents:+d} cent so với A. "
                       "Đây là hai âm sin giữ đều. Lặp A/B, rồi chỉnh fine pitch của một nốt theo số cent trên để so lại.")
    elif topic == "Hợp âm bảy":
        offsets = ((0, 4, 7, 11), (0, 4, 7, 10), (0, 3, 7, 10), (0, 3, 6, 10))[correct]
        first, second = tone(root), chord(offsets)
        explanation = (f"B có bốn nốt cách gốc {root:g} Hz lần lượt 0, {offsets[1]}, {offsets[2]}, "
                       f"{offsets[3]} bán âm. Mẫu chỉ dùng thế gốc. Vẽ bốn nốt này rồi tắt bật nốt bảy "
                       "để nghe màu hợp âm thay đổi.")
    elif topic == "Chuyển hợp âm sau V7":
        tonic = (0, 4, 7)
        dominant = (-5, -1, 2, 5)
        ending = ((0, 4, 7), (-3, 0, 4))[correct] if level < 2 else ((4, 7, 12), (4, 9, 12))[correct]
        first = chord(tonic) if level == 0 else chord((2, 5, 9, 12))
        # A one-second dominant followed by the resolution, with a short fade at the join.
        second = np.where(t < 1, chord(dominant), chord(ending)) * np.minimum(1, abs(t-1)*80)
        name = ("I", "vi")[correct]
        start = "I" if level == 0 else "ii7"
        explanation = (f"Trong giọng trưởng, A là {start}. B chuyển từ V7 sang {name} ở giây 1 của B. "
                       f"Ba nốt cuối cách chủ âm {root:g} Hz lần lượt {ending[0]}, {ending[1]}, {ending[2]} bán âm. "
                       "Bè trầm không luôn là gốc hợp âm. Lặp B, hát nốt giữa rồi dựng lại ba nốt cuối trên đàn.")
    elif topic == "Xác định BPM":
        bpm = TEMPOS[correct]
        first = _pulse_train(rate, len(t), np.arange(.06, 1.95, .5), 600, .04)
        second = _pulse_train(rate, len(t), np.arange(.06, 1.95, 60/bpm), 600, .04)
        explanation = (f"A ở 120 BPM. B cách nhau {60000/bpm:.1f} ms mỗi phách, tương ứng {bpm} BPM. "
                       "Đoạn ngắn có thể bị cắt trước phách cuối. Đặt metronome theo đáp án và so từ tiếng đầu.")
    elif topic in ("Chia phách", "Nhấn lệch phách"):
        bpm = int(rng.integers(120, 145))
        period = 60/bpm
        beats = .04 + period*np.arange(4)
        first = _pulse_train(rate, len(t), beats, 400, .04)
        if topic == "Chia phách":
            divisions = (2, 3, 4, 6)[correct]
            starts = .04 + period*np.arange(4*divisions)/divisions
            second = first + _pulse_train(rate, len(t), starts, 1800, .025)
            explanation = (f"B có {divisions} tiếng cao mỗi phách ở {bpm} BPM, cách nhau "
                           f"{1000*period/divisions:.1f} ms. Lưới này chia đều, chưa có swing. "
                           "Gõ chân theo tiếng thấp, đếm cả tiếng cao trùng chân và dừng trước phách kế.")
        else:
            down = _pulse_train(rate, len(t), beats, 1800, .03)
            off = _pulse_train(rate, len(t), beats+period/2, 1800, .03)
            difference = (12, 6, 3)[level]
            weak = 10**(-difference/20)
            second = first + (weak*down + off if correct else down + weak*off)
            first = first + down + off
            place = "giữa hai phách" if correct else "trùng phách"
            explanation = (f"Ở {bpm} BPM, tiếng cao {place} trong B mạnh hơn tiếng cao xen kẽ {difference} dB. "
                           "Mẫu chỉ đổi cường độ, không dịch thời điểm gõ. Đếm một-và-hai-và theo tiếng thấp, "
                           "rồi vỗ tay ở tiếng cao mạnh hơn.")
    elif topic == "Nhận diện tần số":
        first, second, explanation = frequency_focus(t, level, correct)
    elif topic == "Mono và stereo":
        first, second, explanation = mono_stereo(t, root, level, correct)
    elif topic in EXERCISES:
        first, second, explanation = EXERCISES[topic].render(t, root, level, correct)
    elif topic in MIXING_EXERCISES:
        first, second, explanation = MIXING_EXERCISES[topic](t, root, level, direction)
    else:
        first = tone(root * 3) + tone(root / 2)
        difference = (9, 6, 3)[level] * direction
        second = tone(root * 3) + 10 ** (difference/20) * tone(root / 2)
        explanation = f"Thành phần trầm đổi {difference:+d} dB so với thành phần cao. Nghe lại phần nền dưới nốt cao."
    parts = []
    for part in (first, second):
        windowed = (envelope[:, None] if part.ndim == 2 else envelope) * part
        parts.append(0.12 * windowed / np.sqrt(np.mean(windowed**2)))
    buffer = BytesIO()
    gap = np.zeros_like(parts[0][:rate//4])
    sequence = np.concatenate((parts[0], gap, parts[1]))
    sequence *= min(1.0, 0.85 / np.max(np.abs(sequence)))
    sf.write(buffer, sequence, rate, format="WAV")
    return Trial(buffer.getvalue(), correct, explanation)


def attempt_history(path: Path, topic: str) -> dict[int, tuple[int, int, int]]:
    with database(path) as conn:
        conn.execute(SCHEMA)
        return {i: (level, answer, correct) for i, level, answer, correct in conn.execute(
            "SELECT trial,level,answer,correct FROM ear_attempts WHERE topic=? ORDER BY trial", (topic,))}


def attempts(path: Path, topic: str) -> list[tuple[int, int, int]]:
    return list(attempt_history(path, topic).values())


def listening_totals(path: Path, start: date, end: date) -> list[tuple[str, int, int]]:
    """Count attempts and correct answers in the half-open local date interval."""
    with database(path) as conn:
        conn.execute(SCHEMA)
        return [tuple(row) for row in conn.execute("""
            SELECT topic, COUNT(*), SUM(answer=correct) FROM ear_attempts
            WHERE saved>=? AND saved<? GROUP BY topic ORDER BY topic
        """, (utc_start(start), utc_start(end)))]


def record(path: Path, topic: str, index: int, level: int, answer: int, correct: int) -> bool:
    with database(path) as conn:
        conn.execute(SCHEMA)
        return conn.execute("INSERT OR IGNORE INTO ear_attempts(topic,trial,level,answer,correct) VALUES(?,?,?,?,?)",
                            (topic,index,level,answer,correct)).rowcount == 1


def difficulty(history: list[tuple[int, int, int]]) -> int:
    if not history:
        return 0
    level, answer, correct = history[-1]
    if answer != correct:
        return max(level-1, 0)
    if len(history) >= 3 and all(old == level and a == c for old,a,c in history[-3:]):
        return min(level+1, 2)
    return level


def due_reviews(path: Path, today: date) -> list[tuple[date, str]]:
    with database(path) as conn:
        conn.execute(SCHEMA)
        rows = conn.execute("""SELECT topic, level, answer, correct, saved FROM ear_attempts e
            WHERE trial=(SELECT MAX(trial) FROM ear_attempts WHERE topic=e.topic)""").fetchall()
    due = []
    for topic, level, answer, correct, saved in rows:
        day = datetime.fromisoformat(saved).replace(tzinfo=timezone.utc).astimezone(LOCAL_ZONE).date()
        interval = (2, 4, 7)[level] if answer == correct else 1
        review = day + timedelta(days=interval)
        if review <= today:
            due.append((review, topic))
    return sorted(due)
