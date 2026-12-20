"""Bilingual search vocabulary. Match whole terms, never turn an alias into a claim."""
from functools import lru_cache
import re

from .intent import fold

# Section labels are editorial metadata. Do not grant permissions or bypass revocations.
_TERMS = {
    "Time Signature": "time signature|chỉ số nhịp|số nhịp|nhịp bốn bốn|nhịp ba bốn|nhịp hai bốn|tử số|mẫu số",
    "Durational Symbols": "note value|whole note|quarter note|eighth note|nốt trắng|nốt tròn|dấu lặng|ký hiệu trường độ|ký hiệu nghỉ",
    "Dots and Ties": "dotted|dấu chấm dôi|dấu nối|tie notes|nối qua vạch",
    "Meter": "simple meter|compound meter|duple meter|triple meter|nhịp phức|nhịp kép|chia phách|nhóm phách|6/8",
    "Tuplets": "tuplets|triplets|liên ba|liên năm|chùm ba",
    "Common Rhythmic Notation Errors": "lỗi ký âm|nhóm nốt|nối đuôi|nhóm trường độ|chép tiết tấu|lỗi ghi nhịp|sai nhóm",
    "The Major Scale": "thang trưởng|âm giai trưởng|major scale|gam trưởng|whole and half steps",
    "Minor Scales": "harmonic minor|natural minor|melodic minor|thứ hòa thanh|thứ giai điệu|gam thứ|thứ tự nhiên",
    "Inversion of Intervals Explained": "interval inversion|inverting intervals|đảo một quãng|đảo quãng|nghịch đảo quãng",
    "Augmented and Diminished Intervals": "augmented interval|diminished interval|tritone|quãng tăng|quãng giảm|bốn tăng|năm giảm",
    "Introduction to Triads": "major triad|minor triad|diminished triad|augmented triad|hợp âm ba|triad|bộ ba trưởng",
    "Lead-Sheet Symbols": "lead sheet|chord symbols|ký hiệu hợp âm|hợp âm ký hiệu|ký hiệu chord",
    "Inverted Triads": "đảo hợp âm ba|triad inversions|thế đảo|hợp âm đảo|bè trầm của hợp âm|slash chord",
    'Simple "Sus" Chords': "suspended chord|hợp âm treo|sus2|sus4",
    "Diatonic Chords in Major": "diatonic major|major key chords|điệu trưởng|bậc trong trưởng|giọng trưởng|hợp âm nội giọng trưởng",
    "Diatonic Chords in Minor": "chồng hợp âm thứ|diatonic minor|minor key chords|điệu thứ|hợp âm trong giọng thứ|hợp âm nội giọng thứ",
    "Cadences": "cadence|cadences|kết lửng|kết chính cách|kết hoàn toàn|kết nửa|kết giả|kết đóng|kết mở|kết plagal",
    "Introduction to Seventh Chords": "seventh chord|âm bảy|hợp âm bảy|hợp âm 7|dominant seventh|major seventh|minor seventh",
    "The Circle of Fifths Progression": "circle of fifths|vòng tròn quãng năm|vòng bậc năm|vòng quãng năm|vòng quãng 5",
    "Shorter Progressions from the Circle of Fifths": "ii v i|hai năm một|2 5 1|vòng rút gọn|rút gọn vòng|vòng ngắn|chuỗi quãng năm",
    "The Subtonic VII Chord in Popular Music": "subtonic|bVII|giáng bảy|bảy giáng|hạ bậc bảy|bảy hạ",
    "Harmonic Rhythm": "harmonic rhythm|đổi hợp âm nhanh|nhịp hòa âm|tần suất đổi hợp âm|nhịp thay hợp âm",
    "Harmonic Function": "predominant|chức năng hòa âm|chức năng hợp âm|chủ át|dominant tonic|subdominant",
    "The Best-Seller Progression": "bestseller|best seller|1 5 6 4|I V vi IV|C G Am F",
    "The i–VII–VI–VII Progression": "i vii vi vii|Am G F G|La Sol Fa Sol",
    "Passing Tones": "passing tone|nốt lướt|âm lướt|âm đi qua|nốt đi qua|nốt chuyển",
    "Neighbor Tones": "neighbor tone|neighbour note|thêu trên|thêu dưới|nốt thêu|âm thêu|nốt hàng xóm",
    "Double Neighbor": "double neighbor|thêu kép|thêu cả hai|hai âm hàng xóm",
    "Anticipation": "anticipation|đón trước|đến sớm|nốt đón|báo trước|nốt trước hợp âm",
    "Suspension": "suspension|âm treo|nốt treo|chuẩn bị và giải|giải xuống",
    "Retardation": "retardation|âm trì hoãn|nốt trì hoãn|trì hoãn đi lên|giải lên",
    "Pedal Point": "pedal point|âm trì tục|âm nền giữ|bass cố định",
    "Motive": "motif|motive|mô típ|mô tip|ý nhạc lặp",
    "Melodic Alteration": "melodic alteration|biến tấu giai điệu|biến thể|biến đổi giai điệu",
    "Fragment": "fragment|fragmentation|phân mảnh|mảnh mô típ|mảnh giai điệu",
    "Phrase": "phrase|ranh giới câu|câu nhạc|hết câu|ngắt câu",
    "Subphrase": "subphrase|câu con|nửa câu|ý nhỏ",
    "The Sentence": "sentence|phần tiếp diễn|ý cơ bản|câu phát triển",
    "The Period": "antecedent|consequent|period|cặp câu|câu hỏi đáp|tiền đề|hậu đề",
    "The Elision": "elision|chồng ranh giới|chồng câu",
    "Mode Mixture": "modal interchange|mode mixture|mượn hợp âm|vay mượn|hợp âm mượn|cùng chủ|song song trưởng thứ",
    "Jazz Chord Basics": "jazz chord|extension|nốt chín|bậc chín",
    "How to Write Jazz Chords": "G9|sol bảy|viết hợp âm jazz|xếp nốt jazz",
    "Jazz Chord Voicings": "voicing rộng|voicing jazz|jazz voicing|bè mở|thế gần|thế rộng|xếp bè jazz",
    "behind the beat": "laid back|behind the beat|Palladino|Pino|bass sau phách|bass điện",
    "Recommendation BS.1770-5": "bs 1770|true peak|độ lớn chương trình|itu r|loudness",
    "Mixer Controls": "mixer controls|fader riêng|độc lập trên mixer|volume fader",
    "Piano roll Controls": "bám lưới|bám ô|lưới piano roll|snap|piano roll grid",
    "Start time": "quantizer|quantize|sửa timing|căn lưới|lượng tử hóa",
    "Parameters": "fruity balance",
    "LIMIT (Limiter Controls)": "limiter|limiting|fruity limiter|trang limit",
    "Start knob": "strum|rải hợp âm",
    "Vocal rhythm and pitch": "tương phản tiết tấu|nhịp hát|tiết tấu lời|nhịp lời|vocal rhythm",
    "What double tracking sounds like in popular music": "double tracking|vocal double|hát đúp|hát chồng|thu đúp|nhân đôi giọng",
    "Say Yes": "backing vocals|bè hát|giọng bè|backing vocal",
    "What advice would you give to people mixing R&B": "Reitzas|mixing r b|reverb giọng|vang giọng",
    "How to write a bassline for trap": "bassline trap|bass trap|trap bassline|viết bass",
    "Mixing Your Trap Beat": "mixing trap|mix trap|low end|mix kick|cân mức kick",
    "The release envelope": "release|nhả phím|buông phím|tiếng sau khi ngắt",
    "Drop to silence": "drop to silence|khoảng trống|khoảng lặng|im lặng|ngắt đệm",
    "Verse-Chorus Form · 12.1": "verse chorus|verse-chorus form|cấu trúc verse chorus",
    "The 12-Bar Blues · 12.4": "12 bar blues|blues|blues mười hai ô",
    "MIDI Settings · Input": "midi input|midi settings|enable midi",
    "Note recording filter": "recording filter|thu sự kiện|menu thu|ghi midi",
    "Deselect": "chọn nốt|chọn note|kéo khung|tô nốt|bỏ chọn",
    "Graph Editor": "graph editor|lực hi hat|hi hat velocity",
    "Normalize · Remove DC offset": "lệch dc|dc offset|về tâm",
    "Click Removal": "click removal|xóa tiếng tách|khử click|tiếng click",
    "scipy.signal.welch": "welch|mật độ phổ|power spectral density",
    "scipy.signal.find_peaks": "prominence|find peaks|cực đại cục bộ",
    "scipy.signal.resample_poly": "resample poly|đa pha|đổi tần số lấy mẫu",
    "Discrete Fourier Transform · Implementation details": "numpy fft|tần số âm|fourier|biến đổi fourier",
    "numpy.hanning": "hann|hanning|cửa sổ hann",
    "librosa.beat.beat_track": "beat track|beat tracking|theo dõi phách|tìm phách",
    "librosa.feature.rms": "feature rms|librosa rms|rms theo khung|năng lượng từng khung",
    "librosa.onset.onset_detect": "onset detection|onset detect|khởi âm|onset strength",
}


def normalized(text: str) -> str:
    return " ".join(re.findall("[a-z0-9]+",fold(text)))


@lru_cache(maxsize=1)
def dictionary() -> dict[str, tuple[str, ...]]:
    return {key:tuple(normalized(item) for item in names.split("|")) for key,names in _TERMS.items()}


def matching_sections(text: str) -> dict[str,set[str]]:
    q=" "+normalized(text)+" "
    matches={}
    for section,names in dictionary().items():
        found={name for name in names if " "+name+" " in q}
        if found:
            matches[section]=found
    return matches


def context_weight(section: str, concepts: set[str]) -> int:
    """Prefer the musical task over an incidental description of key or form."""
    if "hop am" in concepts or "chord" in concepts:
        if section=="Minor Scales":
            return -20
        if section=="The Major Scale":
            return -12
    if section=="Introduction to Seventh Chords" and concepts & {"voicing","be mo","jazz","extension"}:
        return -10
    if section=="Motive" and concepts & {"fragment","bien doi","bien the","manh"}:
        return -12
    if section=="Phrase" and concepts & {"elision","subphrase","chong nhau","chia cau"}:
        return -12
    if section=="Verse-Chorus Form · 12.1" and concepts & {"tuong phan","nhip hat","intro","playlist"}:
        return -9
    return 0
