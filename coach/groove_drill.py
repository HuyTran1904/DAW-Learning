"""Render two call-and-response cycles from a single groove target bar."""
from dataclasses import dataclass
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np

from .beat_lab import LANES, RATE, _sounds, _wav
from .groove_review import Target


@dataclass(frozen=True)
class Drill:
    bpm: float
    bar_seconds: float
    practice: bytes
    guide: bytes
    package: bytes


def drill(ref: Target, bar: int, lane: int, speed: int = 100) -> Drill:
    if type(bar) is not int or not 1 <= bar <= ref.bars or type(lane) is not int or not 0 <= lane < 4:
        raise ValueError("Chọn ô và bè nằm trong mẫu.")
    if speed not in (75, 100):
        raise ValueError("Chọn tốc độ 75% hoặc 100%.")
    goals = [g for g in ref.goals if g.bar == bar]
    if not any(g.lane == lane for g in goals):
        raise ValueError("Bè mẫu trống trong ô này. Chọn mốc có nốt mẫu để tập.")
    duration = ref.duration/ref.bars
    length = duration*100/speed
    # One count-in followed by model, response, model, response.
    click, backing, lead = np.zeros((3, round(5*length*RATE)))
    sounds = _sounds()
    t = np.arange(round(.045*RATE))/RATE
    for beat in range(20):
        start = round(beat*length*RATE/4)
        frequency = 1600 if beat % 4 == 0 else 1050
        click[start:start+len(t)] = .21*np.sin(2*np.pi*frequency*t)*np.exp(-110*t)
    for cycle in range(1, 5):
        end = round((cycle+1)*length*RATE)
        for g in goals:
            offset = (g.time-(bar-1)*duration)*100/speed
            start = round((cycle*length+offset)*RATE)
            signal = sounds[g.lane][:end-start]
            fade = np.minimum(1., np.arange(len(signal))[::-1]/(.005*RATE))
            track = lead if g.lane == lane else backing
            track[start:start+len(signal)] += signal * fade * g.velocity/96
    answer = lead.copy()
    for cycle in (2, 4):
        answer[round(cycle*length*RATE):round((cycle+1)*length*RATE)] = 0
    guide = click+backing+lead
    practice = click+backing+answer
    gain = .8/max(.8, *(float(np.max(abs(x))) for x in (guide, practice, lead, backing)))
    model, attempt = _wav(guide*gain), _wav(practice*gain)
    bpm = ref.pattern.bpm*speed/100
    notes = (f"Mẫu {ref.variant} · ô {bar} · {LANES[lane]} · {bpm:g} BPM · 4/4.\n"
             f"Nghe bốn phách đếm. Trong Tap.wav, nghe mẫu ở ô 2 và 4, chơi bè {LANES[lane]} "
             f"ở ô 3 ({2*length:.4f} s) và 5 ({4*length:.4f} s). So với Mau.wav.\n"
             "Trong DAW, đặt Click.wav, Dem.wav và Be-mau.wav cùng giây 0 để dựng Mau.wav. "
             "Tắt Be-mau.wav trong lượt tự chơi. Giữ gain và tắt swing bổ sung.\n"
             "Đầu nốt được co giãn theo tốc độ, âm tổng hợp bị cắt đuôi ở cuối ô. "
             "Để đối chiếu MIDI, thu lại toàn bài ở tempo gốc, không kèm ô đếm.")
    output = BytesIO()
    with ZipFile(output, "w") as z:
        for name, data in (("Mau.wav", model), ("Tap.wav", attempt), ("Click.wav", _wav(click*gain)),
                           ("Dem.wav", _wav(backing*gain)), ("Be-mau.wav", _wav(lead*gain)),
                           ("Huong-dan.txt", notes.encode("utf-8-sig"))):
            z.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    return Drill(bpm, length, attempt, model, output.getvalue())
