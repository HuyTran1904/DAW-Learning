"""Short deterministic rhythm scores. UI markers use the same events as the rendered WAV."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

BPM = 80
BEAT = 60_000 // BPM  # ms
LENGTH = 4 * BEAT
STEP = BEAT / 4
CUES = {
    "fl-slicer": ("Cú cuối đúng phách", "Cú cuối trễ", "Gõ theo bốn mốc trầm. Ở B, chỉ tiếng gõ cao cuối cùng lùi 125 ms. Ba lát đầu giữ nguyên."),
    "fl-slicex": ("Cả vòng trống", "Riêng snare", "Nghe tiếng xì ở phách 2 và 4. B giữ nguyên hai tiếng này và bỏ hai cú khác. Tiếng trầm đều là mốc đếm."),
    "fl-slip": ("Khung ban đầu", "Trượt một tiếng", "Cả hai khung dài bốn phách. B bắt đầu từ tiếng thứ hai của A và để lộ một tiếng mới ở cuối."),
    "fl-gross": ("Phát tiếp", "Lặp lát ngắn", "Ở phách 4, A đi tiếp tới nốt cao. B lặp bốn lần đầu tiếng của phách 3. Đếm cả bốn lần bật lại."),
    "fl-claw": ("Đủ 16 tiếng", "Bỏ mỗi tiếng thứ tư", "Đếm bốn tiếng xì trong một phách. B để trống bước cuối của mỗi nhóm bốn, các bước còn lại giữ nguyên."),
    "fl-loop-steps": ("Một lần", "Lặp theo hàng", "Bè thấp chạy suốt bốn phách. B lặp tiếng gõ cao ở đầu mỗi nhóm bốn bước, A chỉ gõ một lần."),
    "fl-swing-mix": ("Hi-hat thẳng", "Hi-hat nhún", "Gõ cùng tiếng trầm. Mỗi tiếng xì thứ hai trong cặp đến trễ thêm 50 ms ở B. Đây là mức minh họa khi đã có swing toàn cục."),
    "fl-glue": ("Đánh lại nốt La", "Nối thành một nốt", "Ở phách 2, nghe nốt La bật lại trong A nhưng tiếp tục ngân trong B. Thử lại ở phách 4."),
    "fl-random": ("Nhấn 1 và 3", "Nhấn 2 và 4", "Nghe cùng bốn nốt. B chỉ đổi lực nhấn. Hai mẫu cố định minh họa cách thử các biến thể của Levels."),
    "fl-transpose": ("Câu gốc", "Cao một quãng tám", "Hát theo Đô Mi Sol. B nâng ba nốt đó lên 12 bán âm. Nốt Đô thấp cuối câu giữ nguyên làm mốc."),
    "fl-style-atl-trio": ("Chia bốn", "Chia ba", "Gõ theo bốn mốc trầm. Chỉ phách cuối đổi từ bốn tiếng xì sang ba tiếng cách đều."),
    "fl-style-jersey": ("Nhóm 4+2+2", "Nhóm 3+3+2", "Đếm tám nửa phách. B dời tiếng cao thứ hai từ ô 5 về ô 4. Thử gõ theo khi bật lặp."),
    "fl-style-lofi": ("Hat đều", "Hat lơi", "Bản tập chậm ở 80 BPM. Mỗi tiếng xì giữa hai mốc trầm đến muộn thêm 55 ms ở B."),
    "fl-style-jungle": ("Bước 13", "Bước 12", "Nghe chậm tiếng gõ cao cuối sau cú thấp ở bước 11. B rút khoảng cách từ hai bước còn một. Tiếng xì nhẹ lấp các bước trống."),
    "fl-style-drill": ("Phách 2 và 4", "Phách 3", "Chỉ tập lớp snare bằng tiếng xì. Bốn mốc trầm đều nhau ở cả hai bản. Thử vỗ vào phách ba."),
    "fl-style-techno": ("Hai tiếng", "Bốn tiếng", "Đếm các tiếng bật ngắn giữa hai mốc trầm. B gấp đôi mật độ, phách giữ nguyên."),
    "fl-step-roll": ("Một tiếng", "Ba tiếng", "Nghe bước ngay trước phách 2 và 4. B đặt ba tiếng ngắn vào thời gian của một bước."),
    "fl-step-shift": ("Khớp mốc", "Muộn một cú", "Đếm bốn phách. Ở B chỉ tiếng gõ cao thứ hai trễ 75 ms. So với tiếng thứ tư."),
    "fl-swing-trim": ("Nốt chồng", "Ngắt đúng lúc", "Giữ cùng độ nhún. Nghe ngay lúc nốt thấp trở lại, B đã ngắt nốt cao trước đó."),
    "fl-step-burn": ("Lặp đều", "Bỏ cú cuối", "Nghe bốn cặp tiếng. B minh họa việc sửa riêng lần cuối sau khi chuyển bước lặp thành bước thật."),
    "fl-track-shift": ("Cùng lúc", "Trễ cả hàng", "Cả bốn tiếng gõ cao trong B đều muộn 75 ms. Gõ theo mốc trầm và nghe khoảng cách này."),
    "fl-gate-time": ("Giữ dài", "Giới hạn 250 ms", "So độ dài tiếng ở phách 1 và 3. Hai tiếng ngắn còn lại vẫn dài 125 ms."),
    "fl-hat-choke": ("Ngân qua", "Khép lại", "Nghe tiếng xì dài trên phách 1 và 3. B ngắt nó khi tiếng ngắn chen vào giữa hai phách."),
    "fl-arp-rate": ("Hai nốt mỗi phách", "Bốn nốt mỗi phách", "Gõ theo mốc trầm. Đếm số lần giai điệu đổi nốt trước mốc kế tiếp."),
    "fl-quant-zone": ("Chưa căn", "Căn có chọn lọc", "Hai tiếng lệch 45 ms được đưa về mốc ở B. Hai tiếng lệch 130 ms được giữ lại để so sánh."),
    "fl-quant-tail": ("Giữ độ dài", "Giữ điểm cuối", "Nốt gốc vào trễ 150 ms và ngân 500 ms. Sau khi đưa về phách, A ngân 500 ms còn B ngân 650 ms."),
    "fl-pad-dynamics": ("Một màu tiếng", "Đổi theo lực", "Cả hai đều gõ nhẹ rồi mạnh. Ở B cú mạnh còn đổi sang một âm sáng hơn."),
    "fl-pad-cycle": ("Một mẫu", "Hai mẫu luân phiên", "Cùng mức kích và cùng khoảng cách. B đổi giữa hai màu tiếng, thử nhận ra chu kỳ hai cú."),
    "fl-audio-downbeat": ("Dẫn trùng mốc", "Đích trùng mốc", "Hai tiếng đi thành cặp. So lúc tiếng dẫn nhỏ và tiếng đích lớn gặp mốc trầm ở phách 2 và 4."),
    "fl-audio-warp": ("Giữa bị trễ", "Sửa cú giữa", "Nghe ba cú liên tiếp ở ba phách đầu. B chỉ đưa cú giữa về sớm 120 ms."),
    "fl-audio-groove": ("Chia đều", "Theo khuôn", "B dời tiếng giữa phách luân phiên 65 ms về sau rồi 35 ms về trước. Gõ theo nhịp trầm đều."),
    "fl-audio-shift": ("Trùng phách", "Dịch hai cú", "Ở B hai tiếng trên phách 2 và 4 trễ 90 ms. Tiếng trên phách 1 và 3 không dịch."),
}


@dataclass(frozen=True)
class Hit:
    start_ms: float
    duration_ms: float
    hz: int
    level: float = .6
    noise: bool = False


def score(sid: str, changed: bool) -> list[Hit]:
    """Return target sounds only. The four reference pulses are always identical."""
    if sid not in CUES:
        raise ValueError("unknown rhythm score")
    hits: list[Hit] = []
    for i in range(4):
        t = i * BEAT
        even = i % 2 == 1
        if sid == "fl-slicer":
            hits.append(Hit(t + (125 if changed and i == 3 else 0), 135, (245, 490, 330, 490)[i]))
        elif sid == "fl-slicex":
            if even:
                hits.append(Hit(t, 175, 3550, .85, noise=True))
            elif not changed:
                hits.append(Hit(t, 150, 196))
        elif sid == "fl-slip":
            # Two equal windows in one five-hit recording, offset by one beat.
            hits.append(Hit(t, 160, (220, 440, 330, 220, 330)[i + int(changed)]))
        elif sid == "fl-gross":
            if changed and i == 3:
                hits.extend(Hit(t + j*STEP, 160, 330) for j in range(4))
            else:
                hits.append(Hit(t, 160, (262, 262, 330, 392)[i]))
        elif sid == "fl-claw":
            hits.extend(Hit(t + j*STEP, 80, 4900, noise=True) for j in range(3 if changed else 4))
        elif sid == "fl-loop-steps":
            hits.append(Hit(t, 480, 196 if even else 147, .4))
            if changed or i == 0:
                hits.append(Hit(t, 110, 735))
        elif sid == "fl-swing-mix":
            hits.extend(Hit(t + j*STEP + (50 if changed and j % 2 else 0), 65, 5400, noise=True)
                        for j in range(4))
        elif sid == "fl-glue":
            if not changed or not even:
                hits.append(Hit(t, BEAT * (2 if changed else 1), 440))
        elif sid == "fl-random":
            hits.append(Hit(t, 490, (262, 330, 392, 330)[i], .85 if changed == even else .28))
        elif sid == "fl-transpose":
            hz = (262, 330, 392, 131)[i]
            hits.append(Hit(t, 430, hz * 2 if changed and i < 3 else hz))
        elif sid == "fl-style-atl-trio":
            count = 3 if changed and i == 3 else 4
            hits.extend(Hit(t + j*BEAT/count, 60, 5200, noise=True) for j in range(count))
        elif sid == "fl-style-jersey":
            if i in (0, 3) or i == (1 if changed else 2):
                hits.append(Hit(t + (BEAT/2 if i == 1 else 0), 140, 260))
        elif sid == "fl-style-lofi":
            hits.extend(Hit(t + dt, 85, 5300, noise=True) for dt in (0, BEAT/2 + (55 if changed else 0)))
        elif sid == "fl-style-jungle":
            for j in range(4):
                pos = t + j*STEP
                step = 4*i + j + 1
                if step in (1, 11):
                    hits.append(Hit(pos, 130, 190))
                elif step in (5, 12 if changed else 13):
                    hits.append(Hit(pos, 105, 480))
                else:
                    hits.append(Hit(pos, 50, 5100, .25, noise=True))
        elif sid == "fl-style-drill":
            if i in ((2,) if changed else (1, 3)):
                hits.append(Hit(t, 185, 3500, .8, noise=True))
        elif sid == "fl-style-techno":
            hits.extend(Hit(t + j*STEP, 110, 131) for j in range(0, 4, 1 if changed else 2))
        elif sid == "fl-step-roll":
            if not even:
                count = 3 if changed else 1
                hits.extend(Hit(t + 3*STEP + j*STEP/count, 45, 4800, noise=True) for j in range(count))
        elif sid == "fl-swing-trim":
            hits.append(Hit(t, 400, 330))
            hits.append(Hit(t+450, 300 if changed or i == 3 else 410, 494))
        elif sid == "fl-step-burn":
            hits.append(Hit(t, 90, 420))
            if not changed or i < 3:
                hits.append(Hit(t+BEAT/2, 90, 660))
        elif sid == "fl-gate-time":
            hits.append(Hit(t, 125 if even else (250 if changed else 625), 330))
        elif sid == "fl-hat-choke":
            if not even:
                hits.append(Hit(t, BEAT/2 if changed else 900, 3800, noise=True))
                hits.append(Hit(t+BEAT/2, 75, 6600, .85, noise=True))
        elif sid == "fl-arp-rate":
            count = 4 if changed else 2
            for j in range(count):
                hz = (262, 330, 392)[(i*count+j) % 3]
                hits.append(Hit(t + j*BEAT/count, 135, hz))
        elif sid == "fl-quant-tail":
            hits.append(Hit(t, 650 if changed else 500, 392))
        elif sid in {"fl-pad-cycle", "fl-pad-dynamics"}:
            for j in range(2):
                soft = sid == "fl-pad-dynamics" and j == 0
                hits.append(Hit(t+j*BEAT/2, 140, 515 if changed and j else 375, .28 if soft else .65))
        elif sid == "fl-audio-downbeat":
            if even:
                onset = t - 250 if changed else t
                hits.extend((Hit(onset, 85, 880, .33), Hit(onset+250, 240, 330, .78)))
        elif sid == "fl-audio-groove":
            offset = (-35 if even else 65) if changed else 0
            hits.extend((Hit(t, 90, 420), Hit(t+BEAT/2+offset, 90, 660)))
        else:
            if sid == "fl-audio-warp" and i == 3:
                continue
            delays = {
                "fl-step-shift": 75 if changed and i == 1 else 0,
                "fl-track-shift": 75 if changed else 0,
                "fl-audio-shift": 90 if changed and even else 0,
                "fl-audio-warp": 120 if i == 1 and not changed else 0,
                "fl-quant-zone": 130 if even else (0 if changed else 45),
            }
            hits.append(Hit(t + delays[sid], 120, 540))
    return hits


def synthesize(hits: list[Hit], rate: int) -> NDArray[np.float64]:
    audio = np.zeros(round(LENGTH * rate / 1000))
    for hit in hits:
        start = round(hit.start_ms * rate / 1000)
        width = round(hit.duration_ms * rate / 1000)
        t = np.arange(width) / rate
        if hit.noise:
            # A fixed noise stream keeps the shared onset identical when cut short.
            noise = np.random.default_rng(hit.hz).standard_normal(width)
            tone = np.diff(noise, prepend=0) * .19 * np.exp(-3*t)
        else:
            tone = np.sin(2*np.pi*hit.hz*t) * (.55 + .45*np.exp(-32*t))
        edge = np.minimum(1., np.minimum(t, t[::-1]) / .004)
        audio[start:start+width] += hit.level * tone * edge
    return audio


def pair(sid: str, rate: int) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    reference = synthesize([Hit(i*BEAT, 115, 105, .52) for i in range(4)], rate)
    return (reference + synthesize(score(sid, False), rate),
            reference + synthesize(score(sid, True), rate))
