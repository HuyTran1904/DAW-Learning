"""Original equal-time listening scores. The displayed steps drive the local synth."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class Score:
    name: str
    steps: str
    # Sustain this layer once across the exercise, even under repeated notes.
    pedal: tuple[int, ...] = ()

    @property
    def labels(self) -> list[str]:
        return [token.partition(":")[0] for token in self.steps.split()]


@dataclass(frozen=True)
class Study:
    a: Score
    b: Score
    prompt: str


# MIDI pitches from low to high. A single note includes the octave.
VOICES: dict[str, tuple[int, ...]] = {
    "C4+E4": (60, 64), "C4+F4": (60, 65), "A3+F4": (57, 65),
    "C": (48, 55, 60, 64), "Cm": (48, 55, 60, 63), "Dm": (50, 57, 62, 65),
    "D": (50, 57, 62, 66), "D7": (50, 57, 60, 66), "Em": (52, 55, 59, 64),
    "Em7": (52, 59, 62, 67), "E7": (52, 59, 62, 68), "F": (53, 57, 60, 65),
    "F/A": (45, 53, 60, 65), "Fm/A♭": (44, 53, 60, 65),
    "G": (43, 55, 59, 67), "G/B": (47, 55, 59, 67),
    "G7": (43, 55, 59, 65), "Am": (45, 57, 60, 69), "A7": (45, 55, 61, 64),
    "B7": (47, 54, 57, 63), "C7/B♭": (46, 55, 60, 64),
    "Fm": (53, 56, 60), "D♭/F": (53, 56, 61), "Ý": (44, 60, 66),
    "Pháp": (44, 60, 62, 66), "B°7": (47, 56, 62, 65), "G♯°7": (47, 56, 62, 65),
    "C6": (48, 52, 55, 69), "C13": (48, 52, 55, 58, 69),
    "G9": (43, 53, 59, 62, 69), "G7♭9": (43, 53, 59, 62, 68),
    "C4": (60,), "D4": (62,), "E4": (64,), "F4": (65,), "F♯4": (66,),
    "G4": (67,), "G♯4": (68,), "A4": (69,), "B♭4": (70,), "B4": (71,),
    "C5:c": (48, 72), "D5:e": (52, 74), "E5:g": (55, 76), "G5:e": (52, 79),
    "C5": (72,), "D5": (74,), "E5": (76,), "G5": (79,),
    "Am:keys": (57, 60, 64), "F:keys": (53, 57, 60), "F/A:keys": (57, 60, 65),
    "B1": (35,), "E2": (40,),
    "C2": (36,), "G2": (43,), "B♭2": (46,),
    "D+E": (62, 64), "A+B": (69, 71), "E+F": (64, 65),
    "Q4": (48, 53, 58), "Q5": (48, 55, 62), "C+D": (48, 52, 55, 62, 66, 69), "C:a": (48, 52, 55),
    "C↑": (60, 64, 67),
    "Am7": (45, 55, 60, 64), "Dm7": (50, 57, 60, 65), "Cmaj7": (48, 55, 59, 64),
    "F:b": (41, 57, 60, 69), "C:b": (48, 55, 60, 67), "F:a": (53, 57, 60), "F♯°": (54, 57, 60), "G:a": (55, 59, 62),
    "C6¹": (52, 55, 57, 60), "°7¹": (53, 56, 59, 62),
    "C6²": (55, 57, 60, 64), "°7²": (56, 59, 62, 65),
    "C6³": (57, 60, 64, 67), "°7³": (59, 62, 65, 68),
    "C6⁴": (60, 64, 67, 69), "°7⁴": (62, 65, 68, 71),
}

STUDIES = {
    "fl-style-rnb-five": Study(
        Score("Rê ở ô ba", "C4 · D4 · E4 G4 A4 ·", (48, 52, 55)),
        Score("Rê ở ô bốn", "C4 · · D4 E4 G4 A4 ·", (48, 52, 55)),
        "Hát mỗi tiếng trên một nốt. Chỉ tiếng thứ hai vào muộn hơn. Gõ đều bốn phách trong tám ô để nghe vị trí của nó."),
    "fl-style-trap-keys": Study(
        Score("F thế gốc", "Am:keys F:keys Am:keys F:keys"),
        Score("F đảo một", "Am:keys F/A:keys Am:keys F/A:keys"),
        "Lắng nghe nốt cao nhất. A đi từ Mi xuống Đô. B giữ La và Đô ở hai bè dưới, Mi lên Fa ở bè trên."),
    "fl-style-pop-top": Study(
        Score("Đỉnh sớm", "E4 A4 G4 C4", (48, 55)), Score("Đỉnh muộn", "E4 G4 A4 C4", (48, 55)),
        "Thử ngân theo tiếng đàn trên nền Đô và Sol. Nốt La đến ở ô nào? Tắt đàn rồi thử hát lại câu bạn nhớ."),
    "fl-style-kpop-cut": Study(
        Score("Liền tiếng", "C4 E4 G4 – E4 – C4 –"), Score("Lặp tiếng", "C4 E4 G4 – E4 E4 C4 –"),
        "So tiếng Mi đi vào lần cuối trước Đô. B kích lại Mi ở ô sáu, cả hai về Đô ở ô bảy."),
    "fl-style-dem": Study(
        Score("Chỉ nốt gốc", "C2 – – C2 – – C2 –"), Score("Đi theo hợp âm", "C2 – – E2 – – G2 –"),
        "Gõ khi nghe đầu nốt. Hai lượt đều chia 3, 3, 2. B lên Mi rồi Sol trong khi A nhắc lại Đô."),
    "fl-style-techhouse": Study(
        Score("Nghỉ cuối", "C2 · · G2 · C2 · ·"), Score("Si dẫn về", "C2 · · G2 · C2 · B1"),
        "Bật lặp để nghe nốt Si ở cuối B đi lên nửa cung về Đô. So với khoảng nghỉ ở cuối A."),
    "fl-style-dub": Study(
        Score("Thấp trước", "C2 – C2 · G2 G2 B♭2 ·"), Score("Cao trước", "G2 G2 B♭2 · C2 – C2 ·"),
        "Đây là khung nốt để nghe cách cắt câu. B đổi hai nửa bốn ô của A. Hãy gõ theo nhóm ba tiếng ở cả hai lượt."),
    "fl-write-seed-turn": Study(
        Score("Lặp đuôi Đô", "C4 E4 D4 C4 C4 E4 D4 C4", (48, 55)),
        Score("Kết bằng Sol", "C4 E4 D4 C4 C4 E4 D4 G4", (48, 55)),
        "Nghe hai nhóm bốn nốt trên cùng nền Đô và Sol. Chỉ nốt thứ tám đổi. Hãy ngân nốt cuối trước khi nghe B."),
    "fl-write-song-bank": Study(
        Score("Vào sau mốc", "· E4 G4 A4 G4 – · ·", (48,)),
        Score("Có tiếng dẫn", "E4 G4 A4 G4 – · · ·", (48,)),
        "Dùng ô hai làm mốc. Thử đặt cùng tiêu đề bốn tiếng vào A từ ô hai rồi B từ ô một. Để ý tiếng nào rơi vào mốc."),
    "fl-write-verse-gap": Study(
        Score("Đệm cùng lời", "C4 E4 D4 · C4 E4 D4 ·"),
        Score("Đệm đáp cuối", "· · · G4 · · · G4"),
        "Tự đếm và hát ba tiếng ở ba ô đầu mỗi nhóm bốn. A có đàn trùng lúc bạn hát, B chỉ đáp vào ô trống."),
    "fl-write-word-shape": Study(
        Score("Đi xuống", "G4 E4 C4 –"), Score("Đi lên", "C4 E4 G4 –"),
        "Ngân thử cùng ba tiếng trên hai đường nhạc trái chiều. Nốt cuối được giữ dài như nhau."),
    "fl-write-one-pitch": Study(
        Score("Cách đều", "G4 · G4 · G4 · G4 ·"),
        Score("Thành hai nhóm", "G4 G4 · · G4 G4 · ·"),
        "Hai mẫu đều có bốn tiếng Sol. Bỏ cao độ sang một bên, gõ lại hai cách chia nhóm trong tám ô."),
    "fl-write-hook-line": Study(
        Score("Đổi câu đầu", "C4 E4 G4 · D4 F4 G4 ·"),
        Score("Lặp câu chốt", "C4 E4 G4 · C4 E4 G4 ·"),
        "Tự đặt ba tiếng vào nhóm đầu. So nửa sau có đổi hai nốt ở A với câu lặp nguyên ở B."),
    "fl-write-note-span": Study(
        Score("Ngân đều", "C4 – E4 – D4 – G4 –"),
        Score("Buông sớm", "C4 – E4 · D4 – G4 ·"),
        "Gõ ở ô 1, 3, 5 và 7. Đầu nốt giữ nguyên. B cho khoảng nghỉ ngay sau tiếng thứ hai và thứ tư."),
    "fl-write-answer-voice": Study(
        Score("Bè Đô giữ bậc", "C4+E4 – C4+F4 –"),
        Score("Bè về La", "C4+E4 – A3+F4 –"),
        "Giọng trên đều đi Mi tới Fa. Hát bè dưới, ở A vẫn là Đô và ở B đi xuống La. Dấu cộng chỉ hai nốt cùng vang."),
    "fl-write-five-tones": Study(
        Score("Theo bậc", "C4 D4 E4 G4 A4 G4"),
        Score("Lặp và nhảy", "C4 E4 E4 A4 G4 D4"),
        "Hai lượt có sáu tiếng từ cùng năm nốt. Nghe vị trí nốt lặp trong B rồi tự viết cách thứ ba."),
    "fl-write-one-loop": Study(
        Score("Câu cũ", "C4 E4 D4 E4 C4 E4 D4 E4", (48, 55)),
        Score("Câu đáp cao", "C4 E4 D4 E4 G4 – A4 –", (48, 55)),
        "Hai tiếng nền ngân suốt. B thay bốn tiếng cuối bằng hai tiếng cao hơn và ngân dài."),
    "fl-write-hum-first": Study(
        Score("Nhảy xa", "C4 – G4 E4"), Score("Thêm nốt giữa", "C4 E4 G4 E4"),
        "A đi từ Đô lên Sol. B chen Mi sau Đô, rút ngắn tiếng đầu. Nghe xong thử ngân lại khi tắt mẫu."),
    "mtlab-tonicize": Study(Score("Rê thứ", "C Dm G C"), Score("Rê bảy", "C D7 G C"),
        "Tua đến ô 2. Nghe nốt trên cùng F hoặc F♯ đi tới G. Cả hai câu cùng trở về C."),
    "mtlab-apply": Study(Score("Em7 đến Am", "C Em7 Am"), Score("E7 đến Am", "C E7 Am"),
        "Nghe Sol lên La ở mẫu A, rồi Sol thăng lên La ở mẫu B. Bước nào nhỏ hơn?"),
    "mtlab-irregular": Study(Score("Về Am", "C E7 Am"), Score("Rẽ sang F", "C E7 F:b"),
        "Nốt cao cùng về A. Tập trung vào nốt thấp cuối câu, đi tới A hay tới F?"),
    "mtlab-diminished": Study(Score("Từ F", "F:a G:a"), Score("Từ F♯ giảm", "F♯° G:a"),
        "So hai cụm đầu. Chỉ nốt thấp F được nâng lên F♯. Thử hát F♯ lên Sol."),
    "mtlab-naples": Study(Score("Fa thứ", "Cm Fm G Cm"), Score("Napoli đảo một", "Cm D♭/F G Cm"),
        "Nghe ô thứ hai. F và A♭ giữ nguyên, còn C nhích lên D♭. Hát lại riêng nốt cao."),
    "mtlab-sixth": Study(Score("Kiểu Ý", "Ý G"), Score("Kiểu Pháp", "Pháp G"),
        "Nghe hai nốt ngoài A♭ và F♯ tách về hai Sol. Ở B có thêm D trong hợp âm đầu."),
    "mtlab-descent": Study(Score("Bass theo gốc", "C G C F Fm G"),
        Score("Bass đi xuống", "C G/B C7/B♭ F/A Fm/A♭ G"),
        "Bật tốc độ chậm. Hát sáu nốt thấp của B từ Đô xuống Sol. Đếm năm bước nửa cung."),
    "mtlab-keys": Study(Score("Sol trưởng", "C Am D7 G"), Score("Mi thứ", "C Am B7 Em"),
        "So hai điểm nghỉ G và Em. Hai giọng cùng hóa biểu, B7 ở B thêm D♯ để dẫn tới E."),
    "mtlab-pivot": Study(Score("Trở về Đô", "C Em G7 C"), Score("Sang Sol", "C Em D7 G"),
        "Dừng ở Em. Nghe lại hai ô sau rồi thử hát nốt kết C hoặc G. Em nằm trong cả hai giọng."),
    "mtlab-newkey": Study(Score("Kết ở C", "C Am D7 G Em Am G7 C"),
        Score("Kết ở G", "C Am D7 G Em Am D7 G"),
        "Nghe chậm. Câu đầu giống nhau, cặp cuối của B lặp D7 về G. Bạn muốn ngân nốt nào?"),
    "mtlab-direct": Study(Score("Lặp nguyên", "C F G7 C C F G7 C"),
        Score("Lên một cung", "C F G7 C D G A7 D"),
        "So đầu câu hai ở ô 5. Hát theo hai nốt kết C và D trong bản nâng giọng."),
    "mtlab-enharmonic": Study(Score("Dẫn về C", "B°7 C"), Score("Dẫn về Am", "G♯°7 Am"),
        "Hai tên khác nhau ở đầu chỉ cùng bốn phím. Hát B lên C, sau đó G♯ lên A."),
    "mtlab-sequence": Study(Score("Đi tiếp mô hình", "C G Am Em F C"),
        Score("Đổi cặp kết", "C G Am Em Dm G"),
        "Đếm thành ba cặp, chú ý hợp âm đầu mỗi cặp. Lượt nào cho đường C–A–F?"),
    "mtlab-symbols": Study(Score("Không có bảy", "C6 C6"), Score("Thêm Si giáng", "C6 C13"),
        "Nghe cụm thứ hai. La cao vẫn còn trên cùng, mẫu B thêm một nốt Si giáng thấp hơn."),
    "mtlab-altered": Study(Score("Chín tự nhiên", "G9 C:b"), Score("Chín giáng", "G7♭9 C:b"),
        "Hát nốt cao A hoặc A♭ của hợp âm đầu xuống G. So độ lớn của bước đi."),
    "mtlab-pandiatonic": Study(Score("Về chủ", "G7 C G7 C"),
        Score("Các cụm trên nền Đô", "D+E A+B E+F D+E", (48, 55)),
        "Cả hai dùng phím trắng. Nghe bè nền đứng yên ở B và so cảm giác nghỉ khi dừng."),
    "mtlab-fourths": Study(Score("Chồng quãng bốn", "Q4 Q4"), Score("Chồng quãng năm", "Q4 Q5"),
        "So ô thứ hai. Từ cùng C3, nghe C–F–B♭ so với C–G–D cao. Hát nốt cao nhất."),
    "mtlab-poly": Study(Score("Một bộ ba", "C:a C:a"), Score("Thêm bộ ba Rê", "C:a C+D"),
        "Trong ô 2 của B, nghe thêm D–F♯–A trên C–E–G. Thử tách nhóm trên bằng giọng hát."),
    "mtlab-layers": Study(Score("Nền giữ dài", "C5 D5 E5 G5", (48, 52, 55)),
        Score("Nền chuyển động", "C5:c D5:e E5:g G5:e"),
        "Hát bè cao C–D–E–G qua cả hai bản. So ba nốt đệm cùng ngân với từng nốt đệm rải."),
    "mtlab-chorale": Study(Score("Giữ nền Đô", "E4 F4 G4 E4", (48, 52, 55)),
        Score("Đệm từng nốt", "C F G C"),
        "Theo dõi E–F–G–E ở bè trên. Lượt nào bass và bè trong đổi theo từng nốt?"),
    "mtlab-broken": Study(Score("Đánh cùng", "C↑ – – –", (48,)),
        Score("Đánh rải", "C4 E4 G4 E4", (48,)),
        "Chú ý tiếng C trầm liên tục. Đếm số lần khởi âm ở phía trên, một hay bốn?"),
    "mtlab-block": Study(Score("Từng nốt", "C4 · E4 G4 · · · ·"),
        Score("Cả khối", "C↑ · C↑ C↑ · · · ·"),
        "Bật lặp. Cả hai cùng vào ở 1, 2 và sau 2 nửa phách. Dấu chấm là khoảng nghỉ."),
    "mtlab-bass": Study(Score("Bốn phách đều", "C2 – G2 – B♭2 – G2 –"),
        Score("G cuối sớm hơn", "C2 – G2 – B♭2 G2 – –"),
        "Gõ bốn phách theo A, giữ tay đều qua B. Nốt G cuối đến sớm nửa phách ở B."),
    "mtlab-changes": Study(Score("Giữ hợp âm", "Cmaj7 – – – Cmaj7"),
        Score("Turnaround", "Em7 Am7 Dm7 G7 Cmaj7"),
        "Hát theo bass E–A–D–G trước ô cuối. Hai lượt đều đáp trên Cmaj7."),
    "mtlab-scales": Study(Score("Si tự nhiên", "D4 E4 F4 G4 A4 B4 C5 D5", (38, 48, 53, 57, 59)),
        Score("Si giáng", "D4 E4 F4 G4 A4 B♭4 C5 D5", (38, 48, 53, 57, 59)),
        "Tua tới ô 6. So B với B♭ khi cùng có B ngân ở bè đệm Dm13. Nghe lại ở tốc độ chậm."),
    "mtlab-bebop": Study(Score("Bè trên", "C4 D4 E4 F4 G4 G♯4 A4 B4"),
        Score("Bốn bè", "C6¹ °7¹ C6² °7² C6³ °7³ C6⁴ °7⁴"),
        "Hát theo A rồi giữ đường hát trên B. Chỉ số nhỏ đánh dấu các lần đổi thế của mỗi nhóm."),
    "mtlab-neighbor": Study(Score("Bước tới Fa", "E4 F4 E4", (48, 52, 55)),
        Score("Nhảy tới Fa", "C4 F4 E4", (48, 52, 55)),
        "Cả hai cùng kết F–E. So bước liền E–F với bước nhảy C–F khi đi vào nốt giữa."),
    "mtlab-impression": Study(Score("Đô trưởng", "C4 E4 F4 G4", (48, 55)),
        Score("Đô Lydian", "C4 E4 F♯4 G4", (48, 55)),
        "Tua đến ô thứ ba và hát lên Sol. So khoảng cách F–G và F♯–G trên nền giữ nguyên."),
}


def sound(keys: tuple[float, ...], count: int, rate: int) -> NDArray[np.float64]:
    t = np.arange(count) / rate
    envelope = np.minimum(1., np.minimum(t / .012, t[::-1] / .035))
    envelope *= .56 + .44 * np.exp(-4 * t)
    signal = np.zeros(count)
    for pitch in keys:
        phase = 2 * np.pi * (440 * 2 ** ((pitch - 69) / 12)) * t
        signal += np.sin(phase) + .16 * np.sin(2 * phase) + .05 * np.sin(3 * phase)
    return signal * envelope


def synthesize(score: Score, rate: int, seconds: int) -> NDArray[np.float64]:
    """A dash extends the preceding event. A dot is a rest."""
    steps = score.steps.split()
    length = seconds * rate
    audio = sound(score.pedal, length, rate)
    start = 0
    while start < len(steps):
        end = start + 1
        while end < len(steps) and steps[end] == "–":
            end += 1
        if steps[start] != "·":
            lo, hi = start * length // len(steps), end * length // len(steps)
            audio[lo:hi] += sound(VOICES[steps[start]], hi - lo, rate)
        start = end
    return audio
