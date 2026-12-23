"""Offline retrieval vocabulary for relations between musical concepts.

Each alternative requires a separate supporting phrase for every slot. Match
on the learner's own words only, never on expansion text or generated prose.
"""
from functools import lru_cache
from itertools import permutations
import re
import unicodedata

from .music_terms import normalized
from .chord_search import chord_topics
from .intent import accented_non_drum, action_words

_CHANGE="đổi hợp âm|thay hợp âm|chuyển hợp âm|hợp âm mới|hợp âm sau|hợp âm kế|đổi hòa âm|đổi hòa thanh|chuyển hòa âm|hợp âm trước"
_CHORD="hợp âm|chord|hợp âm ba|bộ ba|triad"
_HOLD="giữ nốt|giữ âm|kéo nốt|nốt cũ|nốt treo|ngân qua|nối qua|giữ sang|ngân sang|còn ngân|vẫn ngân|còn vang"
_BACK="về nốt cũ|quay lại|trở lại|trở về|quay về|về lại|về âm cũ|về nốt ban đầu"
_UP="đi lên|lên một bậc|lên nửa cung|giải lên|tiến lên|nhích lên"
_DOWN="đi xuống|xuống một bậc|xuống nửa cung|giải xuống|hạ xuống|lùi xuống"
_STEP="phím bên cạnh|phím kế bên|nốt kế bên|nốt kề|nốt bên cạnh|liền bậc|một bậc|một bước|nửa cung|từng bậc|bước nhỏ"
_THEME="mô típ|motif|motip|ý nhạc|giai điệu|nét nhạc|chủ đề|mô típ nhạc"
_VOCAL="giọng|vocal|bè hát|hát|lời hát|giọng ca|lời ca|lời"
_RNB="r b|rnb|neo soul|rhythm and blues"
_WEB="trên web|trong web|javascript|webaudio|web audio|trình duyệt|audiocontext|browser|web audio api"
_FL="fl studio|fl|fruity|piano roll|playlist|mixer|channel rack"
_ECHO="delay|echo|tiếng lặp|tiếng vọng"
_ROOM="reeverb|reverb|đuôi vang|tiếng vang"
_PLAY="đoạn ghi|file nhạc|đoạn âm thanh|mẫu|tệp âm thanh|sample|đoạn thu|âm thanh|bản ghi|audio buffer|buffer"
_ALT="thay|đổi|thay đổi|thế|thay thế|bỏ|thay cho"
_GAP="im|ngắt|ngưng|dừng hẳn|dừng lại|lặng|khoảng trống|cắt|tắt|ngừng|rút hết|bỏ hết"
_RHYTHM="nhịp|tiết tấu|nhịp điệu|nhịp điệu lời|phách|nhịp hát|tốc độ|trường độ"
_VOICING="bè|voicing|xếp nốt|xếp lại|thứ tự nốt|bố trí|xếp các nốt|vị trí nốt|xếp hợp âm|phân bố nốt|phân phối nốt|phân bổ các nốt|phân bố các nốt|chia bè"
_INSTRUMENT="midi|keyboard|bàn phím|phím đàn|controller|piano điện|đàn ngoài|đàn rời|đàn usb"
_CADENCE="hết câu|cuối câu|cuối đoạn|hết đoạn|chốt câu|dừng lại|kết|kết câu|kết đoạn|dừng ở|kết thúc|kết ở|chốt|điểm nghỉ"
_ROOT="chủ|chủ âm|hợp âm chủ|tonic|bậc i|bậc một|bậc 1"
_BASS="bass|bè trầm|nốt trầm|âm trầm|bè thấp|nốt thấp|bè dưới"
_DAW_MONO="mono|gộp kênh|một loa|hai kênh"
_LIVE="ableton|ableton live|live 12"
# Only a genre name can come from the optional field. Keep the task and
# instrument in the learner's words, even when a saved preference is set.
_STYLE_GROUPS: dict[str, list[tuple[str, ...]]] = {
    "R&B pentatonic · Vocal phrasing": [("r b|rnb|rhythm and blues","ngũ cung|pentatonic|năm nốt|5 nốt")],
    "Atlanta trap · Hat subdivision": [("trap|atlanta","hat|hihat|hi hat","bộ ba|chia ba|triplet|atlanta")],
    "Trap keys · Inversion": [("trap","hợp âm|chord|bè trên","đảo|xa|gần|chuyển êm|mượt|bước nhảy"), ("trap","đảo thế|thể đảo")],
    "Pop topline · Voice memo": [("pop","topline|giai điệu hát|câu hát")],
    "K-pop lead · Stutter": [("kpop|k pop","lead|stutter|lặp giật")],
    "Future beats · Found texture": [("future beats|future beat","texture|lớp nền|âm nền")],
    "Jersey club · Tresillo": [("jersey","kick|trống","3 3 2|tresillo"), ("jersey","trống|nhịp|kick|tresillo|3 3 2")],
    "Lo-fi hip hop · Loose hats": [("lofi|lo fi","hat|hihat|lơi|lệch|nhịp trống")],
    "Jungle break · Displaced snare": [("jungle","kick|snare|trống|break")],
    "Drill pulse · Half time": [("drill","snare|clap|trống|half time")],
    "Drum and bass · Filter motion": [("dnb|drum and bass|drum n bass","bass|cutoff|lọc")],
    "Reggaeton · Cumbia bass": [("reggaeton|cumbia","bass|bassline")],
    "Tech house · Passing tone": [("tech house|techhouse","bass|bassline")],
    "Techno pluck · Sixteenths": [("techno","bass|bassline|pluck")],
    "Dubstep edit · Bass phrases": [("dubstep","bass|bassline")],
}
_STYLE_NAMES = {name for choices in _STYLE_GROUPS.values() for slots in choices
                for name in slots[0].split("|")}
_STYLE_ALIASES = {
    "jersey club": "jersey", "lofi hip hop": "lofi", "lo fi hip hop": "lo fi",
    "melodic trap": "trap", "atlanta trap": "trap", "r n b": "rnb", "d n b": "dnb",
}
_OTHER_STYLES = set("jazz blues rock metal house funk dance disco edm ballad hiphop soul country ambient".split())
_MIX_TERMS = set("eq mix mixing master mastering mixer plugin gain pan reverb compressor lufs clipping".split())


def _selected_style(genre: str, spans: dict[str, list[tuple[int, int]]]) -> str:
    value = normalized(genre)
    style = _STYLE_ALIASES.get(value, value)
    if style not in _STYLE_NAMES or not _STYLE_NAMES.isdisjoint(spans):
        return ""
    if not _OTHER_STYLES.isdisjoint(spans) or "hip hop" in spans:
        return ""
    if not _MIX_TERMS.isdisjoint(spans) or any(t in spans for t in (
        "che nhau", "am luong", "nen tieng", "tach kenh", "cao do sai", "thu am",
    )):
        return ""
    return style


_GROUPS:dict[str,list[tuple[str,...]]]={
    **_STYLE_GROUPS,
    "Mapping formula · Mapping formula": [("knob|núm|điều khiển","sang phải|chiều kim đồng hồ|tăng lên","giảm|đi xuống|nhỏ đi|ngược lại")],
    "Project Timebase · Timebase (PPQ)": [("midi|piano roll|nốt","zoom|phóng to|độ mịn","nấc|chưa mịn|mịn hơn|bước nhỏ|độ chia|độ phân giải")],
    "File Settings · Backup (Autosave)": [("dự án|project|flp|fl studio|fl","thoát đột ngột|bị văng|sập|crash|treo|tắt mất|mất điện","chưa lưu|chưa kịp|save|khôi phục|lấy lại|mở lại")],
    "Pitcher · Speed": [("sửa giọng|chỉnh cao độ|chỉnh giọng|pitcher|sửa cao độ","vuốt|luyến|lướt|chuyển nốt|chuyển giọng","hát|giọng|vocal|tự nhiên|giữ")],
    "Browser extra search folders · Browser extra search folders": [(_FL,"thư mục|folder","sample|tiếng trống|mẫu âm|âm mẫu","không thấy|không hiện|bên trái|tìm kiếm|thêm vào")],
    "How to Record and Mix Vocals · pop filter": [("mic|micro|microphone|thu giọng","phụp|bụp|bụp bụp|bật hơi|chữ p|phụ âm p")],
    "Find Clipping · Start Threshold":[("audacity","đỉnh cắt|cắt đỉnh|clipping|đỉnh bị cắt","chuỗi|nhiều mẫu|liên tiếp|đánh dấu|gắn nhãn|tìm vị trí")],
    "Export Audio · Export Range":[("audacity","xuất|export|render","wav|mp3|flac|toàn bài|cả bài|vùng chọn|đoạn chọn|toàn dự án")],
    "Quality Preferences · Conversion":[("audacity","đổi tần số|chuyển đổi|high quality|real time","xuất|chuyển mẫu|lưu tệp")],
    "Advanced Mixing Options":[("audacity","kênh xuất|kênh đầu ra|output channels|nhiều kênh","nối|ghép|định tuyến|ánh xạ|chọn|gán")],
    "Sample Rates · Bandwidth":[("audacity","tần số lấy mẫu|sample rate|băng thông","cd|nyquist|giới hạn")],
    "Exporting multiple audio files · Split files based on":[("audacity","nhãn|labels|label","xuất|tách|chia|export")],
    "Metadata Tags Editor · Tag and Value fields":[("audacity","tên nghệ sĩ|nghệ sĩ|metadata|tên bài hát|thẻ bài hát","điền|ghi|đọc|sửa|thẻ|kiểm tra|gắn|kèm|metadata")],
    "Project Data Folder · Store relative to the project file":[
        ("dự án|project|flp","thư mục|folder|lưu riêng|chỗ riêng|lưu|tách","ghi âm|thu âm|bản ghi|bản thu|audio|đã thu|tệp thu"),
        ("fl studio|fl|flp","thư mục|folder","ghi âm|thu âm|bản ghi|bản thu"),
    ],
    "Tonicization":[("chủ âm|âm chủ|chủ mới","tạm|tạm thời|thoáng qua|trong chốc lát|khoảnh khắc|chốc lát|trong thời gian ngắn")],
    "Irregular Resolutions of Secondary Chords":[("át phụ|át thứ cấp|secondary dominant","lệch đích|chệch đích|rẽ hướng|giải lừa|không về|không tới|không đến")],
    "Block Chord Accompaniments":[("đệm|đánh hợp âm","nốt|phím","cùng lúc|cùng một lúc|cùng thời điểm|cùng một thời điểm|cùng vang")],
    "Writing Secondary Dominants":[("hợp âm át|âm át|át âm","của nó|của chính nó|của bậc|của hợp âm","tìm|dựng|viết|dẫn"),("hợp âm át phụ|át phụ|át thứ cấp|secondary dominant","viết|lập|xây|tìm|dựng|đi đến|dẫn vào|đặt")],
    "The Neapolitan Chord":[("napoli|neapolitan","thế đảo|đảo một|đảo 1|bass|nốt trầm")],
    "Descending Chromatic Bass Lines":[("bass|bè trầm|đường trầm","đi xuống|hạ dần|trượt xuống|giảm dần","nửa cung|bán cung|chromatic")],
    "Modulations Without Pivot Chords":[("không qua|không dùng|không có|không cần|bỏ qua|không sử dụng","hợp âm chung|hợp âm bản lề|hợp âm cầu nối|pivot chord")],
    "Modulations with Diatonic Pivot Chords":[("giọng cũ|tông cũ","giọng mới|tông mới","hợp âm","thuộc|dùng chung|cầu|chung"),("hợp âm chung|hợp âm bản lề|hợp âm cầu nối|pivot chord","chuyển giọng|đổi giọng|chuyển điệu|sang giọng")],
    "The Fully Diminished Seventh as Pivot Chord":[("bảy giảm|7 giảm|diminished seventh","đối xứng|đổi giọng|chuyển điệu|chuyển giọng|đồng âm")],
    "Polychords":[("hai hợp âm|hai bộ ba|2 hợp âm|hai triad","cùng lúc|cùng một lúc|cùng thời điểm|cùng một thời điểm|đồng thời|chồng lên|cùng vang")],
    "Arpeggiated Accompaniments":[("đệm|tay trái|tay phải","lần lượt|từng nốt một|từng nốt nối tiếp|nối tiếp nhau","hợp âm|chord|nốt"),("đệm rải|rải hợp âm|arpeggio|rải từng nốt","đệm|bass giữ|nốt bass dài|bè trầm giữ|nền trầm|tay trái|tay phải")],
    "Standard Chord Progressions":[("vòng|jazz|vòng hợp âm","ba sáu hai năm|iii vi ii v|3 6 2 5|turnaround")],
    "How to Determine Chord-Scale Relationships":[("thang âm|gam|âm giai|scale","hợp âm|chord","chọn|khớp|phù hợp|tương ứng|ăn với")],
    "Incomplete Neighbor":[("nốt láng giềng|nốt thêu|nốt hàng xóm|âm thêu","không đủ|không trọn|thiếu bước|không đầy đủ")],
    "12.2.1 Arpeggiate":[(_LIVE,"nốt rải|rải hợp âm|hợp âm rải|rải nốt","tốc độ|lặp|nhanh hơn|ngắn hơn|tắt sớm|chậm hơn")],
    "12.2.5 LFO":[(_LIVE,"mpe|midi|nốt ngân|nốt dài","rung cao độ|cao độ rung|lắc cao độ|uốn cao độ tuần hoàn|rung nốt")],
    "12.2.6 Ornament":[(_LIVE,"snare|tiếng trống|trống con|nốt chính|cú đánh chính","gõ nhẹ|gõ phụ|tiếng nhỏ|nốt phụ|cú gõ","trước|sát|kép")],
    "12.2.7 Quantize":[(_LIVE,"lưới|căn chỉnh|làm tròn|căn|thẳng hàng","cuối nốt|đuôi nốt|lúc nhả|thời điểm nhả|điểm kết thúc nốt|mép phải")],
    "12.2.9 Span":[(_LIVE,"nốt|câu đàn|giai điệu","liền tiếng|liền nhau|ngắt tiếng|liền giọng|staccato|nối đuôi","kéo|rút|ngắn|tiếp theo|liên tiếp|kế tiếp")],
    "12.2.10 Strum":[(_LIVE,_CHORD,"quạt|quét|rải dây|quạt dây|quạt chả|quạt đàn|giống guitar")],
    "12.2.11 Time Warp":[(_LIVE,"nốt|midi|gõ|dãy nốt|loạt nốt","nhanh dần|tăng tốc|chậm dần|giảm tốc|dồn dần|giãn dần")],
    "12.2.12 Velocity Shaper":[(_LIVE,"lực nhấn|lực đánh|độ mạnh|velocity|lực phím","chu kỳ|lặp|xoay|đường bao|vẽ đường cong|lên xuống")],
    "12.3.1 Rhythm":[(_LIVE,"tạo|sinh|viết|lập|dựng","trống|gõ|pad|drum","bước|mật độ|số tiếng|số cú đánh")],
    "12.3.2 Seed":[(_LIVE,"ngẫu nhiên|random","sinh nốt|tạo nốt|nốt midi|cao độ|âm vực","giới hạn|khoảng|một bè|không chồng|phạm vi")],
    "12.3.3 Shape":[(_LIVE,"vẽ|đường cong|hình dạng|đường nét","giai điệu|tạo nốt|sinh nốt|chuỗi cao độ")],
    "12.3.4 Stacks":[(_LIVE,"tạo|sinh|thêm|dựng|viết","vòng hợp âm|chuỗi hợp âm|tiến trình hợp âm|dãy hợp âm")],
    "Beats · Physclips · beat frequency":[
        ("hai sóng sin|hai âm|hai nốt|hai dây|hai tiếng|hai tần số|lên dây|so dây",
         "lệch|gần bằng nhau|gần cùng|rất ít|gần nhau|gần trùng|cách nhau ít|nhịp đập",
         "phồng|phách|nhịp đập|lúc to|lúc mạnh|chậm dần|nhanh dần|rung lên"),
        ("lên dây đàn|so dây|chỉnh dây", "nhịp đập|giao thoa|tiếng phồng"),
    ],
    "Chirp · Interpolation":[
        ("tiếng còi|tiếng hú|âm thử|âm sin|tiếng sin|sóng sin","trầm lên cao|cao xuống trầm|tăng dần tần số|quét từ"),
        ("tần số|hz","quãng tám|quãng 8|octave","tăng đều|giảm đều|tăng dần|quét|tuyến tính"),
    ],
    "Noise · Pink noise":[
        ("nhiễu|tiếng xì|tiếng ồn|noise","trắng|white","hồng|pink"),
    ],
    "Tone · Waveform":[
        ("sin|sine|hình sin","vuông|square","cao độ|nghe|màu|họa âm|bồi âm|tiếng|cùng nốt"),
    ],
    "Tremolo · Frequency (Hz)":[
        ("tiếng đàn|mức âm|độ lớn|âm lượng|một nốt|nốt ngân","to nhỏ|nhấp nhô|lúc to|rung lên",
         "chu kỳ|theo nhịp|đều đặn|tốc độ|cao độ|đều đều"),
    ],
    "Reverse · end of the audio":[
        ("đảo chiều|phát ngược|đảo ngược|chạy ngược","cymbal|tiếng gõ|tiếng đàn|tiếng trống|tiếng vang|sample|mẫu âm"),
        ("đuôi tiếng|đuôi âm|phần đuôi","vang lên trước|về đầu|nghe trước|lên trước|ra trước","đầu âm|đầu tiếng|tiếng gõ|phách"),
    ],
    "Echo · Delay time (seconds)":[
        ("tiếng vọng|tiếng dội|tiếng nhại|echo","cách nhau|giãn ra|khoảng trễ|khoảng nghỉ|nhỏ dần|xa hơn"),
    ],
    "Wahwah · moving band-pass filter":[
        ("guitar|tiếng đàn|âm sắc","khẩu hình|tiếng oa|tiếng oeo","đổi|thay đổi|liên tục|dao động"),
        ("thông dải|band pass|bandpass","chạy qua lại|quét qua lại|di chuyển|lên xuống","đàn|tiếng|âm sắc|guitar|lfo"),
    ],
    "Distortion · Hard Clipping":[
        ("cắt phẳng|đỉnh phẳng|bẹt đỉnh|đỉnh bẹt|xén phẳng|đỉnh vuông","họa âm|bồi âm|ráp|gắt|méo tiếng|sóng sin"),
    ],
    "Change Speed and Pitch · Speed Multiplier":[
        ("băng|tốc độ|tiếng|phát","nhanh gấp đôi|chạy nhanh|chạy chậm|nhanh hơn|phát nhanh","lên tông|lên cao|cao lên|đổi cao độ|xuống tông|thấp xuống"),
    ],
    "Half Steps and Whole Steps":[("mi lên fa|mi tới fa|si lên đô|si tới đô","ngắn hơn|phím trắng|khoảng cách","khoảng|cung|bước"),("phím|phím đàn","sát cạnh|sát bên|cạnh bên|liền kề|kề nhau|ngay cạnh","bao nhiêu cung|mấy cung|bán cung|nửa cung"),
        ("một cung|nguyên cung|1 cung|cả cung","nửa cung|bán cung|bán âm","phím|đàn|piano|bao nhiêu|mấy|bằng")],
    "Pitch":[("âm cao|âm thấp|cao thấp|cao độ|độ cao","tần số|dao động|rung nhanh|rung chậm")],
    "Notation":[("khóa nhạc|khóa sol|khóa fa|khóa đô|khóa trên khuông","dòng kẻ|khe|dòng nhạc|đọc nốt|tên nốt|vị trí nốt|khuông")],
    "Octave Registers":[("cùng tên|đều tên|tên nốt|cùng là đô|cùng nốt","số phía sau|số sau|con số|số bên cạnh|đánh số|khác số|quãng tám")],
    "Accidentals":[("dấu thăng|dấu giáng|dấu bình|dấu hóa","trước nốt|trước một nốt|hết ô|ô tiếp|qua vạch|còn hiệu lực|tác dụng|hủy dấu")],
    "Analyzing Chords":[(_CHORD,"nốt gốc|âm gốc|gốc hợp âm","quãng tám|quãng 8|tìm|xác định|nhận ra|sắp lại|thu gọn")],
    "Afterbeats and Offbeats":[("phần đệm|đệm|nhấn|gõ|đánh","giữa hai phách|giữa các phách|giữa phách","chính|lớn|nhịp|tiếng")],
    "Texture":[("kết cấu|kết cấu nhạc|lớp nhạc","độc lập|bè|giai điệu"),("giai điệu|đường bè|bè giai điệu","độc lập|song song|đệm theo","nhiều|cùng vang|cùng lúc|có đệm|một bè")],
    "Form in pop/rock music – Formal functions":[("điệp khúc|chorus|hook","đoạn mới|đoạn khác|đoạn nối|cầu nối|tương phản","quay lại|trở lại|cuối bài|lần cuối|cuối cùng")],
    "Minor Key Signatures":[("dấu thăng|dấu giáng|dấu hóa","đầu khuông|đầu bản|đầu bài|sau khóa|đầu dòng|sau dấu khóa","thứ|minor"),("hóa biểu|bộ dấu hóa|dấu hóa ở đầu","thứ|minor")],
    "Major Key Signatures":[("dấu thăng|dấu giáng|dấu hóa","đầu khuông|đầu bản|đầu bài|sau khóa|đầu dòng|sau dấu khóa","trưởng|major"),("hóa biểu|bộ dấu hóa|dấu hóa ở đầu","trưởng|major")],
    "Scale Degree Names":[("tên|gọi là gì|tên gọi","các bậc|bậc âm|từng bậc|bậc một|bậc năm|bậc bảy|bậc 1|bậc 5|bậc 7","gam|giọng|âm giai|thang âm")],
    "Roman Numerals of Diatonic Seventh Chords":[("la mã|roman numeral|roman numerals","hợp âm bảy|hợp âm 7|nốt bảy|v7|vi7|ii7|im7|seventh")],
    "Learning Music · Adding more notes":[("liên tục|liên tiếp|lần lượt","từng bán cung|từng nửa cung|từng bán âm"),("phím trắng đen|phím đen trắng|phím đen và trắng|phím trắng và đen","liền nhau|liên tiếp|tuần tự|lần lượt")],
    "Learning Music · Modes":[("phím trắng|cùng các nốt|cùng tập nốt|cùng bộ nốt","nốt chủ|âm chủ|nốt kết|chủ âm|nốt trung tâm")],
    "Learning Music · 19-tone":[("19|mười chín","quãng tám|quãng 8|octave","chia|phần|bậc|bước|khoảng|nấc")],
    "Learning Music · Whole tone":[("gam|thang âm|âm giai","liên tiếp|nốt tiếp|cách đều|nốt sau|từng nốt","một cung|1 cung|nguyên cung"),("thang âm|gam|âm giai","từng một cung|chỉ có nguyên cung|mỗi bước một cung|toàn bước nguyên|toàn các bước nguyên")],
    "Learning Music · Octatonic":[
        ("thang tám âm|thang tám nốt|thang âm tám nốt|thang 8 âm|thang âm 8 nốt","xen kẽ|luân phiên|nửa cung|bán cung"),
        ("thang âm|âm giai|gam|bước","nửa cung|bán âm|bán cung","một cung|nguyên cung|hai bán âm","luân phiên|lặp lại|xen kẽ|xen nhau")],
    "Learning Music · Pentatonic":[("thang âm|gam|âm giai","năm nốt|5 nốt|năm âm|5 âm|năm bậc|5 bậc")],
    "Learning Music · Beat and tempo":[("bpm|tempo","bằng nhau|như nhau|giống nhau|cùng tốc độ","nhanh hơn|chậm hơn|khác tốc độ|nhanh chậm"),("beat|phách","gõ chân|dậm chân|nhịp chân|đập chân|vỗ tay đều")],
    "Learning Music · Tempo and genre":[("tempo|bpm|tốc độ","dòng nhạc|thể loại|thể nhạc|phong cách")],
    "Learning Music · Backbeats":[("phách|nhịp","hai và bốn|hai và thứ tư|hai và thứ bốn|2 và 4|hai bốn|2 4","vỗ|nhấn|clap|snare")],
    "Learning Music · Make melodies":[("viết|sáng tác|làm|nghĩ|tạo","melody|giai điệu","dễ hát|đơn giản|đơn tuyến|ngân nga")],
    "Learning Music · Make basslines":[("bass|bè trầm|bassline","hợp âm|hòa âm|hòa thanh","trống|nhịp trống|drum|tiết tấu")],
    "Learning Music · Ride variations":[("melody|giai điệu|câu nhạc","muộn|sớm|lùi|dịch|trễ","một phách|1 phách|một beat")],
    "Piano roll Snap to scale · Snap incoming MIDI":[(_FL,"midi|nốt|cao độ","đúng gam|theo gam|theo thang âm|vào gam|theo âm giai|vào thang âm")],
    "Piano roll Chord Stamp · Chord Stamp":[(_FL,"chèn|tạo|đặt|thêm","hợp âm|chord","dưới|bè cao|trên cùng|cao nhất|bè trên")],
    "Slicex · Regions":[
        ("loop|vòng trống|vòng sample|vùng cắt|slicex","phím|bàn phím|midi","riêng|chỉ phát|gán|đánh lại|kích hoạt"),
    ],
    "Gross Beat · Time":[
        ("stutter|lặp giật|lặp ngắt|giật lặp|nhắc lại nhanh","beat|điệp khúc|chorus|đoạn chuyển|gross beat"),
        ("time slot|gross beat","lặp|ngắt|đảo thời gian|stutter"),
    ],
    "Playlist Slip · Slip Edit":[
        ("mép|biên|hai đầu|khung","trượt|dịch|đổi đoạn|thay đoạn","clip|playlist|audio|âm thanh"),
    ],
    "Piano roll Claw Machine · Trash every":[
        ("bỏ|xóa|bớt|loại","nốt|hi hat|hat","định kỳ|theo chu kỳ|cứ mỗi|cứ bốn|cứ hai|cứ ba|cứ 4|cứ 2|cứ 3"),
    ],
    "Channel Rack Loops · Loop step channels":[
        ("kênh trống|hàng trống|hàng gõ|kênh ngắn|bốn bước|4 bước","lặp|chạy hết|lặp lại","pattern|câu đàn|bè dài|kênh dài"),
    ],
    "Channel Swing Mix · Set swingmix for selected":[
        ("swing|độ nhún|đung đưa","chỉ|riêng|từng|tất cả","hi hat|hat|hàng trống|kênh|channel"),
    ],
    "Piano roll Glue · Glue contiguous":[
        ("nối|dán|gộp|ghép","nốt","cùng hàng|chạm nhau|sát nhau"),
        ("dán|gộp|ghép","nốt","cùng cao độ"),
        ("piano roll|pianoroll|midi|fl studio|fl","nối","cùng cao độ|cùng độ cao"),
    ],
    "Piano roll Randomizer · Seed":[
        ("velocity|lực đánh|nhấn mạnh nhẹ|độ mạnh","random|ngẫu nhiên|nhiều cách|biến thể","piano roll|fl|nốt|giai điệu"),
        ("seed","levels|randomizer|pattern"),
    ],
    "Fruity Slicer · Slice":[("fruity slicer|slicer|loop|vòng lặp|vòng trống","slice|lát cắt|cắt nhỏ|chặt nhỏ","piano roll|nốt|midi")],
    "Piano roll Flip · Flip Horizontally":[(_FL,"lật|đảo ngược|đọc ngược|chạy ngược|phát ngược","nốt|giai điệu|thứ tự|câu nhạc")],
    "Piano roll Flam · Before":[(_FL,"snare|tiếng trống|cú đánh|trống con","sát nhau|nhát phụ|nốt phụ|cú phụ|liền sát|hai cú"),
                                  (_FL,"snare|tiếng trống|trống con","gõ nhẹ|tiếng nhỏ|gõ phụ","trước|sát")],
    "Piano roll Chopper · Time Multiplier":[(_FL,"nốt dài|một nốt|note dài","chia|cắt|chặt|tách","ngắn|mẫu|nhiều nốt|đều")],
    "Piano roll Scale Levels · Multiply":[(_FL,"velocity|lực đánh|lực nhấn","nhân|tỉ lệ|tỷ lệ|gấp đôi|cùng một lượng|cộng thêm")],
    "Piano roll Articulate · Articulate":[(_FL,"nốt|note|giai điệu","nối liền|liền tiếng|ngắt tiếng|nối đuôi|legato|staccato")],
    "Piano roll Limit · Limit selector":[("key limiter",), (_FL,"giới hạn|hạn chế|bó hẹp|ép|thu hẹp","âm vực|vùng phím|khoảng cao độ|tầm nốt|cao độ|tầm giọng")],
    "Piano roll Arpeggiator · Range pattern":[(_FL,"rải|arpeggio","quãng tám|quãng 8|octave")],
    "Find next empty":[(_FL,"mẫu nhịp|mẫu trống|mẫu mới","chỗ trống|mẫu tiếp|mẫu kế|tìm ô|tìm mẫu|vị trí trống"),(_FL,"mẫu mới|mẫu tiết tấu|mẫu trống|pattern","thêm|tạo|giữ mẫu|trống tiếp|mới")],
    "Pattern Layers · Split by channel":[("pattern|patterns","tách|chia|split","kênh|từng bè|nhạc cụ|channel|channels")],
    "Automation Hold · Hold":[("automation|tự động hóa","hold|nhảy bậc|giữ mức rồi nhảy|chuyển mức tức thì")],
    "Transport · Pat/Song mode":[("pat","song"), ("pattern","chỉ nghe|chỉ phát|bấm play|nhấn play|chế độ song|song mode"),
                                 ("nhấn play|bấm play|play","cả bài|toàn bài|cả playlist")],
    "Project Time Signature · Set as time signature":[
        ("fl|fl studio|dự án|project","time signature|số chỉ nhịp","ở đâu|chỗ nào|nằm đâu|mục nào|vào đâu"),
        ("dự án|project|fl|fl studio","đổi|đặt|chỉnh|chuyển|cài","nhịp 3 4|nhịp 6 8|nhịp 4 4|số chỉ nhịp|ba phách|3 phách|time signature")],
    "Piano roll Slide · Slide Toggle":[("trượt cao độ|nốt slide|slide note|vuốt cao độ","piano roll|808|bass|nốt đang ngân|nốt dài")],
    "Piano roll Transpose · Transpose one octave up":[("nâng|hạ|dịch|chuyển|tăng|giảm","quãng tám|quãng 8|octave|12 bán âm|mười hai bán âm","cả câu|toàn bộ nốt|tất cả nốt|piano roll|cả giai điệu|cả đoạn|câu bass|câu đàn"),("transpose","piano roll","nốt|khoảng cách|cao độ")],
    "Channel Rack Groups · Group selected":[("gom|nhóm|group|lọc","channel rack")],
    "Piano roll Ghost Channels · Ghost channels":[("ẩn|hiện|bật|tắt","ghost note|ghost notes|nốt mờ|nốt bóng")],
    "Deselect":[("piano roll|nốt midi","thu ngắn|rút gọn|làm ngắn|ngắn lại","nốt|note"),
        ("piano roll|nốt midi","chiều dài|rút ngắn|chọn nhiều|một nốt|bỏ chọn|độ dài|bỏ vùng chọn")],
    "MIDI":[("tệp mid|file mid|file midi|tệp midi","tạo|xuất|ghi ra|lưu|chuyển|phần mềm khác")],
    "LIMIT (Limiter Controls)":[("fruity|fl studio|master","limiter|giới hạn đỉnh|chặn đỉnh")],
    "30.40 Utility":[("ableton|live","gộp|mono|thu hẹp","trầm|thấp|bass|sub")],
    "Playlist Clip Mute · Mute":[(_FL,"tắt|mute|bỏ tiếng","một đoạn|một clip|riêng clip|từng clip")],
    "Playlist Song Loop · Song loop":[(_FL,"loop|lặp|lặp lại","bỏ|bỏ qua|trừ","mở đầu|intro|đoạn đầu")],
    "Audio Clip Stretch · Stretch clips":[(_FL,"kéo giãn|co giãn|căng|kéo dài","clip|sample|file âm thanh|file audio|đoạn thu")],
    "Audio Clip Crossfade · Create crossfade":[(_FL,"nối|ghép|chồng","audio|clip|đoạn thu","click|tách|khựng|mượt|liền mạch")],
    "Step retrigger · Rep": [(_FL,"một bước|một step|trong bước","nhiều lần|đánh dồn|lặp lại|chia nhỏ|đánh nhanh|chẻ|lặp trong"), ("graph editor|step sequencer","rep|repeat")],
    "Step offset · Shift": [(_FL,"một cú|một bước|một step|riêng cú","snare|trống|clap|hi hat|graph editor","muộn|trễ|chậm lại"), ("graph editor","shift|lệch bước")],
    "Swing note overlap · Truncate": [("swing","dính|chồng|chạm nhau|chồng lấn|truncate|nuốt nốt")],
    "Loop variation · Burn to pattern": [("bước mờ|bước ảo|ghost steps","bước thật|thành nốt|ghi lại|chuyển|sửa"), ("burn","pattern|looping channels|selected channels")],
    "Channel offset · Time Shift": [(_FL,"cả kênh|nguyên kênh|cả hàng|tất cả các bước","trễ|dịch sau|muộn|lùi lại")],
    "Channel gate · Gate": [(_FL,"nốt dài|nốt quá dài|độ dài nốt|thời lượng nốt","giới hạn|rút|tối đa"), ("channel settings|time","gate")],
    "Hat choke · Cut Groups": [("hat đóng|hi hat đóng|closed hat|closed hi hat","hat mở|hi hat mở|open hat|open hi hat","cắt|ngắt|dừng|chặn|tắt")],
    "Channel arpeggio rate · Time": [(_FL,"rải hợp âm|nốt rải|arpeggiator|arp","rải nhanh|nhanh hơn|chậm hơn|tốc độ|time|tốc độ rải")],
    "Quantizer window · Sensitivity": [("quantize|quantise|quantizer|căn|chỉnh nhịp","gần lưới|gần vạch|sensitivity|độ nhạy")],
    "Quantizer note ends · Leave duration": [("quantize|quantise|quantizer|căn nhịp","giữ độ dài|giữ đuôi|giữ thời lượng|leave duration|leave end time|điểm kết thúc|giữ trường độ")],
    "FPC layer accents · Velocity Range": [("fpc|pad","mạnh và nhẹ|mạnh nhẹ|nhẹ và mạnh|theo lực|theo velocity|velocity range|đổi mẫu theo lực")],
    "FPC repeated hits · Cycle": [("fpc|pad","cycle|round robin|luân phiên|thay phiên|lần lượt đổi")],
    "NewTime first beat · Downbeat Marker": [("newtime|new time","đầu ô nhịp|phách một|phách 1|phách đầu|downbeat"), (_FL,"loop|bản thu","lấy đà|nhịp dẫn","phách một|phách đầu|phách 1|đầu ô nhịp")],
    "NewTime local edit · Warp Marker": [("newtime|new time","một cú|một tiếng|một điểm|warp marker"), (_FL,"loop|bản thu|audio","riêng một cú|riêng một tiếng|một cú gõ|một cú","kéo|dịch|sửa|căn")],
    "NewTime groove transfer · Groove pattern": [("newtime|new time","groove|khuôn nhịp|nhịp nhún|độ nhún")],
    "NewTime grouped shift · Shift Markers": [("newtime|new time","nhiều marker|nhiều mốc|nhóm mốc|nhóm điểm|một nhóm|shift|cùng lúc|một nhóm cú")],
    "NewTone single pitch · Fine tune": [("newtone|new tone","fine tune|vi chỉnh|một nốt|một chữ|cent|nửa cung")],
    "NewTone glide · Transition": [("newtone|new tone","transition|nối nốt|chuyển nốt|chuyển cao độ|giữa hai nốt|chỗ luyến")],
    "NewTone vowel colour · Formant": [("newtone|new tone","formant|cộng hưởng|màu giọng|màu nguyên âm")],
    "NewTone note split · Cut mode": [("newtone|new tone","cut mode|cắt|tách|chia|gộp|nhận nhầm","khối|hai nốt|một nốt|nốt hát|sai nốt"), ("newtone|new tone","cut mode")],
    "NewTone note timing · Note edges": [("newtone|new tone","mép|ranh giới|đầu chữ|đuôi chữ|cuối chữ|kết thúc chữ|nhả chữ")],
    "NewTone vocal transcription · Send to piano roll": [("newtone|new tone","piano roll|midi|send score|send to piano roll"), (_FL,"giọng hát|câu hát|giai điệu hát|tiếng hát|vocal","thành midi|sang midi|thành nốt|ra piano roll")],
    "Pitcher tracking floor · Minimum Frequency": [("pitcher","min|minimum frequency|tiếng ù|nhiễu trầm|bắt nhầm tiếng trầm|ngưỡng dưới|tần số thấp nhất")],
    "Pitcher target notes · Notes": [("pitcher","gam|scale|key|nốt đích|sai tông|đổi tông|chọn tông|notes")],
    "Pitcher note exception · Bypass": [("pitcher","bypass|bỏ qua một nốt|bỏ sửa|không sửa một nốt|giữ nguyên nốt luyến")],
    "Pitcher harmony input · Harmonize": [("pitcher","harmonize|tạo bè|bè trên|hát bè|midi out|nối midi|port|hòa giọng")],
    "Pitcher reference channel · REF": [("pitcher","ref|pitch reference|kênh tham chiếu|chọn kênh|independent|hai kênh|stereo")],
    "Melodic variation · Pitch": [("mô típ|motif|câu nhạc|giai điệu","bớt nhàm|đổi đuôi|giữ nét|biến tấu mô típ|biến thể mô típ")],
    "Lyric imagery · Senses": [("lời bài hát|ca từ|lời nhạc|lời hát","hình ảnh|chi tiết|chung chung|trừu tượng")],
    "Lyric rhyme · End patterns": [("gieo vần|vần liền|vần chéo|sơ đồ vần|vần cuối",)],
    "Song ideas · Starting point": [("tiêu đề|tên bài","sáng tác|bắt đầu|viết nhạc|viết bài"), ("lưu|gom|giữ","ý tưởng","bài hát|sáng tác|giai điệu")],
    "Song revision · Editing": [("lời thừa|câu thừa|dòng thừa","cắt|bỏ|bớt|rút"), ("bản nháp","sửa|biên tập|rút gọn")],
    "Verse space · Accompaniment": [("verse|phiên khúc","chừa khoảng|chừa chỗ|chen lời|chen vào lời|lấn lời")],
    "Word painting · Contour": [("giai điệu|âm nhạc|nhạc|nốt","nghĩa của từ|theo nghĩa|minh họa lời|diễn tả lời")],
    "Repeated note · Hook": [("hook|melody|giai điệu|điệp khúc","chỉ một nốt|chỉ dùng một nốt|một cao độ|chỉ 1 nốt|chỉ dùng 1 nốt|1 cao độ|mỗi một nốt")],
    "Chorus recall · Hook line": [("hook|chorus|điệp khúc","dễ nhớ|khó nhớ|câu chốt|nhớ lâu")],
    "Melodic duration · Length": [("melody|giai điệu","dài ngắn|độ dài nốt|ngắt dài|đổi trường độ")],
    "Bridge lyric · Perspective": [("bridge|đoạn cầu","viết lời|lời|kể|góc nhìn|kể gì")],
    "Vocal harmony · Anchor notes": [("bè hát|bè phụ|bè dưới|bè trên|viết bè","nốt trụ|nốt neo|theo hợp âm|đổi hợp âm|chỏi")],
    "Major pentatonic · Five tones": [("giai điệu|viết nhạc|melody","ngũ cung|năm nốt|5 nốt|năm âm|5 âm")],
    "Single loop · Contrast": [("một loop|1 loop|một vòng lặp|một vòng đệm","viết|sáng tác|làm bài|phát triển")],
    "Melody first · Humming": [("giai điệu|melody|nhạc","không có đàn|không cần đàn|ngân trước|ngân nga|không cầm đàn")],
    "Timbre first · One shot": [("tiếng gõ|one shot|âm sắc","ý nhạc|làm ý|sáng tác|viết nhạc|bắt đầu")],
    "Timed writing · Sketch": [("viết nhạc|viết bài|phác bài|sáng tác","mười phút|10 phút|giới hạn thời gian|hẹn giờ")],
    "Mixer Polarity · Invert phase":[(_FL,"đảo pha|lật pha|đảo cực tính|đảo cực")],
    "Mixer Stereo Routing · Swap channels":[(_FL,"đổi bên|đảo bên|đổi kênh|đảo kênh|hoán đổi","trái|phải|stereo")],
    "Fruity Limiter Sidechain · Sidechain to this track":[("fruity limiter|fl studio|fl","sidechain|side chain|ducking"), (_FL,"kick|trống cái","bass|808","né|nhường|tụt xuống|hạ xuống|nhỏ đi|nhỏ xuống|lùi xuống")],
    "Fruity Limiter Knee · KNEE":[("fruity limiter|limiter của fl","knee|chuyển vào nén")],
    "Parametric EQ 2 Audition · Band solo on shift":[("peq2|peq 2|eq 2|eq2|parametric eq","solo|nghe riêng")],
    "Parametric EQ 2 Slope · Filter Slope":[("peq2|peq 2|eq 2|eq2|parametric eq","độ dốc|slope|gentle|steep"), (_FL,"eq|lọc|bộ lọc","độ dốc|dốc hơn|cắt dốc|slope")],
    "Parametric EQ 2 Bandwidth · BW":[("peq2|peq 2|eq 2|eq2|parametric eq","bw|bandwidth|độ rộng|bề rộng|thu hẹp|mở rộng"), (_FL,"eq","band|dải|vùng","độ rộng|thu hẹp|mở rộng|rộng hơn|hẹp hơn")],
    "Reeverb 2 Low Cut · L.CUT":[("reeverb|reeverb 2|reverb 2","low cut|l cut|lọc trầm|cắt trầm|bị ù|bị đục"), (_FL,_ROOM,"cắt|giảm|lọc|bớt","bass|trầm|dải thấp")],
    "Reeverb 2 Predelay · DELAY":[("reeverb|reeverb 2|reverb 2","predelay|pre delay|trễ đầu|khoảng trễ"), (_FL,_ROOM,"predelay|pre delay|độ trễ đầu|trễ đầu")],
    "Reeverb 2 Stereo Field · SEP":[("reeverb|reeverb 2|reverb 2","độ rộng|thu hẹp|mở rộng|sep"), (_FL,_ROOM,"mở rộng|thu hẹp|rộng hơn|hẹp hơn|độ rộng|lan rộng")],
    "Delay 3 Ping Pong · Ping pong":[("delay 3|fruity delay","qua lại|đổi bên|ping pong|trái phải"), (_FL,_ECHO,"hai bên|2 bên|trái phải|chạy qua|qua lại|đổi bên|ping pong"),(_FL,_ECHO,"trái","phải")],
    "Delay 3 Feedback Filter · Feedback Cutoff":[("delay 3|fruity delay","lọc|cutoff|tối dần|filter"), (_FL,_ECHO,"tối dần|đục dần|bớt sáng|lọc feedback|lọc hồi tiếp")],
    "Mixer Automation Timing · Compensate automations":[("automation|đường điều khiển","bị trễ|độ trễ|bù trễ|lệch|pdc")],
    "Fruity Parametric EQ 2":[("fruity|fl studio|fl","eq hai|eq 2|peq2|parametric eq|equalizer")],
    "Operator":[("ableton|live","fm|điều tần|bốn bộ dao động|operator")],
    "Simpler":[("simpler","sample|mẫu|attack|đầu tiếng|chơi mẫu")],
    "Jazz Scales · 31.9":[
        ("solo|ứng tác|ngẫu hứng","jazz","âm giai|gam|thang âm|scale"),
        ("dm7|hợp âm thứ bảy|hợp âm m7","nốt kết|nốt chốt|kết câu","đổi|thay|màu|chọn"),("chơi jazz|ứng tác|ngẫu hứng|improvise","thang|scale|dorian|gam|điệu thức")],
    "CHVRCHES":[("bury it|chvrches","phần|đoạn|chuyển|cấu trúc|verse|chorus")],
    "Award Tour · hooks":[("hip hop|hiphop|rap","hook|điệp khúc")],
    "Bury It · synthpop":[("synthpop|synth pop|bury it|chvrches","hai điệp khúc|lặp lại|trở lại|hai chorus")],
    "Get Up, Stand Up · skank rhythm":[("reggae","hợp âm|đệm|giữa hai phách|nghịch phách")],
    "Good Life · intricate rhythm":[("techno","bass|bè trầm","ngắn|gọn|kick đều")],
    "Under Mi Sleng Teng · three repeated patterns":[("dancehall","bass|bè trầm|bassline")],
    "Never Tell You · empty space":[("dub techno","bass|bè trầm|bassline")],
    "Ni - Ten - Ichi - Ryu · textural density":[("drum and bass|drum n bass|dnb","đoạn|mật độ|thưa|dày|bố cục")],
    "Shorter Progressions from the Circle of Fifths":[("hai thứ bảy|bậc hai thứ|ii7|iim7","năm bảy|năm át|v7","một trưởng|về một|imaj7|về chủ"),("hai năm một|ii v i|2 5 1","hòa thanh|vòng|jazz|tiến trình")],
    "ABAC Form":[("đoạn thứ ba|phần thứ ba|đoạn ba","trở lại|quay lại|lặp lại|giống|nhắc lại","mới|khác|tương phản")],
    "How to Write Jazz Chords":[("xếp|viết|dựng|thành lập","hợp âm chín|hợp âm 9|hợp âm jazz|nốt chín|át chín")],
    "Introduction to Triads":[("hai nốt|2 nốt|hai âm|hai quãng","xếp|chồng|thêm","quãng ba|quãng 3","nốt gốc|âm gốc|hợp âm gì"),
        ("ba âm|ba nốt|bộ ba|tam âm","giảm|tăng|chồng quãng ba|chồng lên|chồng hai quãng|trưởng|thứ")],
    "The Subtonic VII Chord in Popular Music":[("chủ âm|âm chủ","thấp hơn|bên dưới|dưới","một cung|nguyên cung|hai bán âm","gốc|hợp âm|hòa âm"),("đô trưởng|giọng trưởng|gam trưởng","si giáng|bậc bảy giáng|bậc 7 giáng|bb|bảy thứ|bảy hạ|giáng vii","hợp âm|hòa âm|pop")],
    "The Best-Seller Progression":[("đô sol|c g|i v","la thứ fa|am f|vi iv")],
    "The i–VII–VI–VII Progression":[("am g f|la thứ sol fa|la thứ sol trưởng fa trưởng|i vii vi","về g|lên g|lại g|về sol|lên sol|lại sol")],
    "How to Analyze Jazz Chords":[("bass|âm trầm|nốt trầm","khác gốc|không phải gốc|không phải âm gốc|thiếu gốc","jazz|hợp âm bảy|maj7"),("bỏ âm gốc|không có gốc|vắng nốt gốc|bỏ nốt gốc|bỏ gốc|thiếu nốt|không có bass","jazz|hợp âm bảy|hợp âm mở rộng")],
    "Motive":[("ý nhạc|nét nhạc|nhóm nốt|cụm nốt|giai điệu","ngắn|vài nốt|nhỏ","trở lại|quay lại|lặp lại|lặp đi|lặp nhiều|xuất hiện lại|xuất hiện nhiều"),
        ("giai điệu ngắn|câu ngắn|mẩu nhạc|nhóm nốt|nhóm mấy nốt|vài nốt|cụm nốt|ý nhạc|hình tiết tấu|nét nhạc|đoạn nhạc ngắn","xuất hiện lại|lặp đi|trở đi|nhắc lại|xuất hiện nhiều|lặp lại|cứ quay lại|trở đi trở lại")],
    "Phrase":[("giai điệu|nét nhạc|bài hát","chỗ thở|chỗ ngắt|lấy hơi|điểm dừng|ngắt hơi","từng câu|chia câu|các câu|thành câu"),("kết thúc|ngắt|điểm dừng|điểm thở|lấy hơi|ngắt hơi|chỗ thở|ranh giới","câu giai điệu|câu nhạc|câu hát|một câu|câu trong nhạc")],
    "Subphrase":[("câu nhạc|câu hát|câu dài","hai vế|vế nhỏ|hai ý nhỏ","ranh giới|ngắt|tách|chia|giữa"),("chia câu|chia nhỏ|tách|cắt|chia một|chia thành","câu|giai điệu|một câu nhạc|dài|nhạc","vế|ý ngắn|ý nhỏ|cụm ngắn|cụm nhỏ|đoạn ngắn|hai phần|phần nhỏ")],
    "The 12-Bar Blues · 12.4":[("blues|blue","12 ô|mười hai|12 bar|vòng|quay vòng|quay lại|đếm ô")],
    "Verse-Chorus Form · 12.1":[("verse|đoạn kể|phần kể chuyện|phiên khúc","điệp khúc|chorus|đoạn lặp|đoạn chính|hook"),
                                ("cấu trúc|hình thức|dạng bài","điệp khúc|chorus","lặp lại|quay lại|trở lại")],
    "behind the beat":[("bè trầm|bass|bass guitar","vào sau|đi sau|chơi sau|sau trống|sau kick|muộn|chậm|lùi|sau phách|sau nhịp|trễ|lơi|laid back","neo soul|pino|palladino|r b|rnb|band")],
    "p. 64":[("trọng âm|điểm nhấn|nhấn|nhấn nhá","các bè|nhiều bè|các lớp|từng bè|giữa các bè",_RNB)],
    "Parameters":[
        ("nhạc đệm|nhạc nền|phần đệm","giảm|hạ|nhỏ lại","fader|thanh trượt|cần gạt"),
        ("giảm|hạ|kéo xuống","nhạc nền|nhạc đệm|tiếng đệm","ca sĩ hát|vào lời|một câu|giọng vào|đang hát|lúc hát"),
        ("nhạc nền|nhạc đệm|đệm","nhỏ xuống|lùi lại|hạ xuống|nhỏ đi|giảm đi","câu hát|một câu|một đoạn|lúc hát|khi hát|khi có giọng"),("vẽ|điều khiển|tự động hóa|automation|tự động|thay đổi|theo từng câu|theo thời gian|từng đoạn","gain|mức|volume|âm lượng","fader|thanh trượt|cần gạt|plugin riêng|núm riêng|nút riêng|giữ nguyên fader")],
    "Creating Automation Clips":[
        (_FL,"từ nhỏ tới to|từ nhỏ đến lớn|từ to tới nhỏ|to lên|nhỏ xuống|tăng dần|giảm dần","ô nhịp|trong vài ô|theo thời gian|không cần vặn|không phải vặn"),
        (_FL,"lớn dần|to dần|nhỏ dần|tăng dần|giảm dần","qua hai ô|ô sau|từng ô|theo thời gian|vài ô|trong hai ô|mấy ô"),("âm lượng|volume|tiếng","tự to dần|tự nhỏ dần|tự lớn dần|tự tăng dần|tự giảm dần"),
        ("playlist|fl studio|fl","vẽ|đường cong","mức âm thanh|độ lớn|volume|âm lượng"),
        (_FL,"đường điều khiển|vẽ|tự động|đường cong","nút|núm|âm lượng|nhỏ dần|lớn dần|tắt dần|mở dần|tham số"),(_FL,"núm|tham số|thông số|nút vặn|cutoff","tự chạy|tự mở|tự đóng|theo thời gian|đường cong|vẽ đường|tự đổi|tự động")],
    "Piano roll Controls":[
        ("piano roll|cuộn piano","dịch|xê dịch|kéo|đẩy|nhích","dính|hít|bám|mắc|khóa","vạch|ô|lưới"),
        ("piano roll|cuộn piano","dời|dịch|đẩy|kéo","bass|bè trầm","kick|phách|trống cái"),("piano roll|cuộn piano","nốt|note","theo ô|nhảy từng ô|từng vạch|theo vạch|vào ô","tự nhảy|nhảy|bám|khóa|tự dính|kéo"),
        ("bass|bassline","kick","đánh trước|đi trước|vào trước|vào sau|vào muộn|chậm hơn","sau đó|rồi|mới vào|nghe khác|vào sau"),("piano roll|cuộn piano","bước nhảy|độ chia|độ mịn|độ phân giải|bước lưới"),("hút|dính|bám|nhảy|khóa","vạch chia|vạch lưới|lưới|ô chia","nốt|piano roll|note")],
    "Start time":[("nắn|căn|canh|chỉnh|kéo","nốt|đầu nốt|nốt đánh lệch","nhẹ|gần đúng phách|gần phách|không ép|không đều hẳn"),
        ("nốt|note|nhịp","lệch|chơi tay|bằng tay|đánh tay","gần lưới|về lưới|gần phách|sát phách"),("canh|căn|chỉnh|sửa|nắn","tự động|vừa đủ|giữ cách|giữ cảm giác","nhịp|đầu nốt|phách|timing"),("điểm bắt đầu|vị trí bắt đầu|thời điểm vào","độ dài|trường độ","midi|note|nốt|fl|piano roll"),("căn|canh|nắn|sửa|chỉnh","lệch phách|lệch nhịp|đầu nốt|nốt lệch|nốt trễ","tự động|vừa phải|một phần|đánh tay|giữ độ nhún"),("căn|sửa|chỉnh|nắn|đưa","đầu nốt|điểm đầu|thời điểm bắt đầu|đầu các nốt","phách|timing|vạch|nhịp|lưới"),("căn|kéo|chỉnh|nắn|sửa|dời","nốt lệch|nốt trễ|nốt sớm|nốt muộn|nốt midi|timing","lưới|phách|nhịp|thẳng hàng|đúng giờ")],
    "MIDI note":[("pad|pad trống|fpc|mặt trống|ô trống midi","phím|nốt|midi|gán|kích|ánh xạ")],
    "MID":[("phần chung|phần giống|giống nhau|trùng nhau","trái phải|kênh trái|hai kênh|hai bên","tách|lấy|nghe riêng|giữ lại"),("mid|giữa ảnh stereo","kênh|hai bên|side|stereo|giống nhau|thành phần chung|hai phía"),("cộng|trung bình|chia hai|lấy tổng","trái|kênh trái|kênh l","phải|kênh phải|kênh r")],

    "Time Signature":[
        ("hai số|hai chữ số|hai con số", "khóa sol|khóa fa|sau khóa|đầu bản nhạc|xếp dọc|chồng nhau"),
        ("6 8|3 4|4 4|2 4|9 8","số 8|số 4|số dưới|mẫu số","đơn vị|nghĩa|biết|nốt|phách"),("hai số|hai con số|hai chữ số","chồng|trên dưới|sau khóa|sau dấu khóa"),("chữ số|số ở|con số","bên dưới|bên trên|trên cùng|dưới cùng","3 4|2 4|4 4|6 8|số chỉ nhịp"),("hai con số|hai chữ số|số trên|số dưới|4 4|3 4|2 4|số đầu|hai số","đầu bản nhạc|đầu khuông|ô nhịp|khuông nhạc|chỉ nhịp|phách")],
    "Dots and Ties":[("nốt|cao độ","ngân|ngân tiếp|kéo dài|giữ lại|giữ tiếp","ô kế|ô tiếp|ô sau|qua ô|sang ô|vạch nhịp","ký âm|ghi nhạc|không gõ lại|không đánh lại|không chơi lại"),
        ("hai nốt cùng|cùng nốt|cùng cao độ|cùng độ cao","nối|kéo qua|qua vạch|ngân qua|buộc"),
                     ("đặt chấm|chấm|dấu chấm","sau nốt|trường độ|bên phải|kéo dài|nốt đen")],
    "Durational Symbols":[("điền|bao nhiêu|mấy nốt","móc đơn|móc kép|nốt đen|nốt trắng","ô nhịp|4 4|3 4|6 8"),("trường độ|dài bằng|dài gấp|giá trị|kéo dài|bao nhiêu phách","nốt đen|nốt trắng|móc đơn|nốt tròn|lặng đen|móc kép")],
    "Tuplets":[
        ("ba âm|ba nốt|3 âm|3 nốt", "hai âm|hai nốt|2 âm|2 nốt", "vào chỗ|thay cho|thời gian|đều nhau|chia đều"),
        ("móc đơn|nốt móc|nhóm nốt","số 3|số ba|chữ số 3","phách|chùm|cụm|nhóm"),("một phách|1 phách","chia đều|chia|đều nhau","ba cú|3 cú|ba phần|3 phần|ba lần|3 lần|ba tiếng|ba nốt"),
        ("ba nốt|ba tiếng|chia ba|chia đều ba|3 nốt|3 tiếng","hai nốt|hai tiếng|cách đều|thời gian của|cùng phách|một phách|1 phách|2 nốt|thay hai")],
    "Meter":[
        ("sáu móc đơn|6 móc đơn|sáu nốt móc|6 nốt móc", "đếm hai|đếm 2|nhóm hai|hai nhóm", "đếm ba|đếm 3|nhóm ba|ba nhóm"),
        ("mạnh","nhẹ|yếu","vỗ tay|gõ theo|phách|trong ô|ô nhịp"),("3 4","6 8","nhấn|phách|phân biệt|đếm|nhịp"),("sáu|6|ba|3|nhóm hai|nhóm ba|nhóm 3|đơn hay kép","phách lớn|hai nhóm|chia đôi|chia ba|phách mạnh|phách nhỏ|trọng âm|phách chính")],
    "Common Rhythmic Notation Errors":[
        ("chép|ký âm|ghi nhạc|viết nhịp", "dễ đọc|nhìn|dễ thấy|rõ", "phách|đầu phách|phách mạnh"),
        ("viết|ghi|chép|nhóm","cụm|nhóm|gộp","đầu phách|mỗi phách|từng phách|rõ phách"),("chia nhóm|ghép nhóm|nhóm nốt|nối đuôi|chép|ký âm|ghi nhạc|ghi nốt|chép nhạc|gạch nối|gộp|tách nhóm","đầu phách|phách mạnh|rõ phách|từng phách|vạch nhịp|móc kép|móc đơn|đuôi nốt")],
    "The Major Scale":[("đô đến đô|đô tới đô|đô lên đô|c đến c|c tới c","phím trắng","phím đen|nửa cung|bán cung"),
        ("phím trắng","gam|thang âm|âm giai","đô|c"),("giọng trưởng|thang âm trưởng|gam trưởng|đô trưởng|âm giai trưởng","bước cung|nửa cung|từng cung|cấu tạo|thứ tự cung|cung liền|cung và nửa")],
    "Minor Scales":[("gam thứ|thang âm thứ|âm giai thứ|giọng thứ","ba dạng|ba cách|đi xuống|lúc lên|đi lên và đi xuống"),("giọng thứ|điệu thứ|gam thứ|âm giai thứ|thang âm thứ|thang thứ|la thứ|thứ tự nhiên","âm dẫn|nâng bậc|nâng nốt|nốt thứ bảy|bậc 7|bậc bảy|lên xuống|thang âm")],
    "Introduction to Intervals":[("đếm|cách|tính|cách nhau","quãng mấy|quãng gì|quãng nào|mấy quãng"),("hai nốt|hai âm|tên quãng","khoảng cách|đếm bậc|cách nhau bao nhiêu|cách nhau mấy|mấy cung|bao nhiêu cung|cách mấy")],
    "Inversion of Intervals Explained":[
        ("âm thấp|âm cao|nốt thấp hơn|nốt cao hơn", "lên|xuống", "quãng tám|quãng 8|octave"),
        ("nốt dưới|nốt trên|nốt thấp|nốt cao|âm dưới|âm trên|đảo|đổi chỗ","quãng tám|quãng 8|quãng ba|quãng sáu|quãng bốn|quãng năm|quãng hai")],
    "Augmented and Diminished Intervals":[("quãng|khoảng cách hai nốt","tăng","giảm","tên nốt|bậc|bán cung|nửa cung"),("quãng đúng|quãng trưởng|quãng thứ","hẹp hơn|rộng hơn|thu hẹp|mở rộng|giảm đi|tăng thêm"),("sáu bán âm|sáu nửa cung|6 nửa cung|6 bán âm|sáu bán cung|6 bán cung|ba cung|3 cung|tăng và giảm|fa thăng|sol giáng","quãng|chia đôi|tritone|đô|đồng âm|viết khác")],
    "Lead-Sheet Symbols":[("chữ m|chữ cái|dấu cộng|dấu tròn|viết tắt|ký hiệu|chữ nhỏ","hợp âm|chord|trưởng thứ|trưởng hay thứ|bass")],
    "Chord Symbol Specifics":[("ký hiệu|cách ghi|ghi|viết","hợp âm mở rộng|chord mở rộng")],
    "Inverted Triads":[
        ("hợp âm|bộ ba|triad", "nốt trầm nhất|âm trầm nhất|nốt dưới cùng|âm thấp nhất"),
        (_BASS,"nốt thứ ba|nốt thứ năm|âm ba|âm năm|bậc ba|bậc năm","đảo|thế|hợp âm ba"),(_CHORD,"dưới cùng|ở dưới|ở đáy|nốt thấp nhất|không ở bass|đổi bass|ở bass|nằm thấp nhất|bè thấp nhất|ở thấp nhất|xuống thấp nhất|xuống dưới cùng|xuống bass|đặt thấp nhất|đảo thứ|đảo một|đảo hai|đảo 1|đảo 2")],
    'Simple "Sus" Chords':[(_ALT,"nốt thứ ba|âm thứ ba|bậc thứ ba|nốt ba|nốt 3|quãng ba|bậc ba|âm ba|âm 3","bậc hai|bậc bốn|nốt thứ hai|nốt thứ tư|nốt hai|nốt bốn|nốt 4|nốt 2|quãng bốn|quãng hai|âm bốn|âm thứ tư|âm thứ hai")],
    "Diatonic Chords in Major":[("gam trưởng|giọng trưởng|đô trưởng|thang trưởng","xây|chồng|hợp âm nào|các bậc|từng bậc|bậc ii|hợp âm trên")],
    "Diatonic Chords in Minor":[("gam thứ|giọng thứ|la thứ|thang thứ","hợp âm át|chồng|hợp âm nào|các bậc|từng bậc|bậc v|mi trưởng|v trưởng")],
    "Cadences":[
        ("cuối câu|kết câu|câu kết|kết đoạn|cuối đoạn", "dấu phẩy|chấm câu|chấm hết|dấu chấm|dừng hẳn"),
        ("hợp âm cuối|hai hợp âm|cặp hợp âm","câu nhạc|cuối câu|hết câu","chấm hết|dấu phẩy|ngắt câu|chấm câu|kết hẳn"),
        ("dừng ở|dừng trên|kết ở|kết trên|kết bằng","hợp âm át|hợp âm v|bậc năm|bậc v","lơ lửng|dang dở|chưa xong|chưa hết|chưa kết thúc"),
        (_CADENCE,"kết tại|kết ở|hợp âm v|bậc v|bậc i|chủ âm|âm át|v và|v i|lửng|trọn|khép|chưa xong|chưa hết")],
    "Introduction to Seventh Chords":[
        ("chồng ba âm|ba nốt|hợp âm ba|bộ ba", "xếp thêm|chồng thêm|thêm|đặt thêm", "quãng ba|quãng 3"),
        (_CHORD,"trưởng bảy|bảy át|thứ bảy|bảy trưởng|bảy thứ|trưởng 7|thứ 7|át 7"),("bộ ba|hợp âm ba|triad|hợp âm 3","thêm quãng ba|thêm nốt|chồng thêm|thêm âm|thêm một quãng")],
    "The Circle of Fifths Progression":[("gốc|hợp âm|bass|gốc hợp âm","xuống một quãng năm|xuống một quãng 5|lên một quãng bốn|lên một quãng 4|xuống quãng năm|xuống quãng 5|xuống từng quãng năm|xuống từng quãng 5|lên quãng bốn|lên quãng 4|xuống năm|lên bốn|cách quãng năm|theo quãng năm|giảm quãng năm")],
    "Harmonic Rhythm":[
        ("hợp âm|hòa thanh|hòa âm|chord", "mỗi phách|từng phách|mỗi ô|mỗi nhịp", "đổi|thay|chuyển", "lần|giữ|kéo dài|liên tục"),
        ("hai phách|một phách|bốn phách|nửa ô|hai ô","thay|đổi|chuyển","hợp âm|hòa âm|chord","tốc độ|tempo|bpm|nhanh|gấp"),(_CHORD,"mỗi ô|trong một ô|trên một ô|mỗi nhịp|mỗi phách","tempo|bpm|tốc độ|mấy lần|bao nhiêu lần"),("bao lâu|mấy phách|bao nhiêu ô","sang|chuyển sang|chuyển qua|đổi sang","hợp âm|chord|hòa âm"),("vòng hợp âm|hợp âm|hòa âm|chord","mấy phách|bao nhiêu phách|bao nhiêu ô|mấy ô|mấy lần","giữ|đổi|chuyển|thay|kéo dài"),("đổi hợp âm|thay hợp âm|chuyển hợp âm|hòa thanh|đổi chord|vòng hòa âm","ô|mỗi phách|theo phách|nhanh chậm|bao lâu|tốc độ|mấy lần|bao nhiêu lần|dày hơn")],
    "Harmonic Function":[(_CHORD,"ổn định|căng thẳng|hút về|cảm giác về","về nhà|về chủ|quay về|về gốc|về bậc một"),("chức năng|vai trò","hợp âm|chord","về chủ|về âm chủ|về bậc một|chuẩn bị át"),("bậc hai|bậc bốn|bậc ii|bậc iv","bậc năm|bậc v|át","về chủ|về âm chủ|trở về chủ|về bậc một"),("nhóm hợp âm|nhóm chức năng|chức năng|vai trò","sang át|hợp âm át|chuẩn bị át|đến át|về át|át âm|bậc v"),("hòa thanh|chức năng|hòa âm","t s d|t d s|chủ âm|hạ át"),("hòa thanh|hòa âm|hợp âm","ổn định|tạo căng|sức căng","nhóm|vai trò|chức năng|giải quyết"),(_ROOT,"át|âm át|át âm|dominant|hợp âm át|bậc v|tiền át|hạ át|về chủ")],
    "Mode Mixture":[("mượn|vay|vay mượn","giọng thứ|thứ cùng|hợp âm thứ|điệu thứ|giọng trưởng","chủ|âm chủ|cùng tên|cùng giọng|cùng gốc"),("đô trưởng|trưởng|gam trưởng|giọng trưởng","iv thứ|fa thứ|hợp âm mượn|mượn từ|thứ cùng tên|cùng chủ|mượn của")],
    "Suspension":[("nốt nghịch|âm nghịch|âm treo|âm giữ|nốt giữ","giải|đi|giải quyết","xuống|xuống dưới|đi xuống|hướng xuống"),(_HOLD,_CHANGE,_DOWN)],
    "Retardation":[
        ("hòa âm đổi|đổi hợp âm|chuyển hợp âm|hợp âm đổi", "nốt cũ|âm cũ|ngân tiếp", "lên nốt|lên bậc|đi lên|nhích lên"),
        ("nốt nghịch|âm nghịch|âm treo|âm giữ|nốt giữ","giải|đi|giải quyết","lên|lên trên|đi lên|hướng lên"),("âm giữ|nốt giữ|nốt ngân|âm treo|nốt treo","giải quyết|giải",_UP),(_HOLD,_CHANGE,_UP)],
    "Passing Tones":[
        ("chen|chèn|xen|chêm|thêm vào", "ở giữa|vào giữa|nằm giữa", "liền|liền bậc|liền mạch|quãng ba"),
        ("ngoài hợp âm|ngoài phần đệm|âm nghịch|nốt nghịch","nằm giữa|liền bậc|nối|đi tiếp|đi qua","cùng chiều|cùng hướng|một chiều|một hướng"),("nối|đi qua|chen|chèn|lướt qua|lấp|điền vào","hai nốt|hai âm|quãng ba|quãng 3","nốt ở giữa|âm ở giữa|nốt giữa|liền bậc|âm trung gian|một nốt|một âm|từng bậc|cùng hướng|một hướng")],
    "Neighbor Tones":[
        ("phím bên cạnh|phím kế bên|nốt bên cạnh|nốt kế bên", "về ngay|về lại|trở lại|trở về|quay về", "phím|nốt|âm|trang trí"),
        ("nốt xuất phát|nốt ban đầu|âm ban đầu|nốt đầu tiên",_BACK,"bước lên|bước xuống|nốt kế|nốt bên|nốt ngoài"),("nốt giữa|âm giữa|âm phụ|nốt phụ",_BACK,"bước|bậc|liền|lên|xuống"),(_BACK,_STEP,"nốt|giai điệu|âm gốc|âm chính|âm cũ")],
    "Double Neighbor":[("trên|cao hơn|lên","dưới|thấp hơn|xuống","quanh|thêu|về nốt|trở về|quay lại|âm chính|nốt chính|âm gốc")],
    "Appoggiatura":[
        ("nốt ngoài hợp âm|nốt nghịch|âm nghịch", "phách mạnh|đầu phách", "đi từng bước|liền bậc|đi xuống|đi lên|giải về"),
        ("nhảy tới|nhảy vào|nhảy lên|nhảy xuống|đến bằng bước nhảy","giải|đi liền bậc|phách mạnh|vào phách|lùi một bậc")],
    "Escape Tone":[
        ("từng bước|liền bậc|từng bậc", "nhảy xuống|nhảy lên|nhảy ra|nhảy ngược", "trang trí|ngoài hợp âm|nốt phụ"),
        ("một bước|liền bậc|từng bậc","ngoài hợp âm|nốt nghịch","bật ngược|nhảy ngược|nhảy ra|bật lại"),
        ("một bước|liền bậc|một bậc|từng bước|từng bậc","ngược|ngược lại|đổi hướng|đảo hướng","nhảy|quãng nhảy|nhảy ra"),("vào liền bậc|liền bậc vào|đến liền bậc|bước vào|đi từng bậc","nhảy|thoát ra|ra bằng bước nhảy")],
    "Anticipation":[("nốt|giai điệu|âm mới","chạm trước|đánh trước|đi trước|hát trước|đón trước","hợp âm chưa tới|hợp âm kế|hợp âm sắp tới|hợp âm tiếp theo"),("nốt|giai điệu|tiếng hát","đi trước|tới trước|đến sớm|vào sớm","đổi hợp âm|chuyển hợp âm|đổi hòa âm"),("hòa âm chưa đổi|chưa chuyển hợp âm|trước khi đổi hợp âm|trước khi hòa âm đổi","nốt|giai điệu|âm mới","ô sau|hợp âm sau|hợp âm tới|hợp âm mới"),("sớm|đón|đến trước|đánh trước|hát trước|vào trước|chơi trước|xuất hiện trước","hợp âm sau|hợp âm kế|hợp âm tới|hợp âm tiếp|hợp âm mới|chuyển hợp âm|đổi hợp âm|hòa âm sắp tới|hòa âm tới|hòa thanh mới|hòa thanh sau|hợp âm sắp tới")],
    "Pedal Point":[
        ("bè dưới|bè trầm|bass|bè thấp", "ngân nguyên|ngân mãi|ngân một|giữ nguyên|giữ một", "đổi hợp âm|chuyển hợp âm|đổi hòa âm|hòa âm đổi"),
        (_BASS,"đứng mãi|đứng nguyên|giữ suốt|giữ mãi|chỉ một nốt|lặp một nốt","hợp âm|hòa âm|hòa thanh|chord"),
        (_BASS,"giữ|ngân|kéo dài|đứng yên|đứng im|nằm im|giữ nguyên|ở nguyên|một cao độ|không đổi|lặp lại","hợp âm|hòa âm|hòa thanh|chord")],
    "Melodic Alteration":[
        ("đổi|sửa|thay|thay đổi", "cao độ|vài nốt|vài cao độ|nốt nhạc", "nhận ra|nhận thấy|nhận diện", "giai điệu|câu|nét nhạc|mô típ"),
        (_THEME,_ALT,"cao độ|vài nốt|vài cao độ|một số nốt|hướng đi"),(_THEME,"đổi hướng|đảo chiều|đảo ngược|lật ngược|ngược hướng|đổi tiết tấu|giữ tiết tấu|đổi nhịp|đảo nét")],
    "Fragment":[
        ("lấy|giữ|trích|tách|cắt", "nốt đầu|nốt cuối|âm đầu|âm cuối", "mô típ|motif|mô tip|nét nhạc|ý nhạc"),
        (_THEME,"trích|giữ đuôi|lấy đuôi|lấy đầu|lấy phần|tách đuôi|lấy đoạn|phần đầu|phần đuôi|nửa đầu|nửa sau|riêng đuôi|đoạn cuối|mấy nốt cuối|mấy nốt đầu|vài nốt cuối|vài nốt đầu|mẩu|mảnh|một phần|cắt nhỏ|hai nốt đầu|cắt ra")],
    "The Sentence":[("hai ô|2 ô","lặp|lặp lại|nhắc lại","bốn ô|4 ô","phát triển|phân mảnh|tiếp diễn"),("ý|ý nhạc|mô típ","lặp|nhắc lại|lặp lại","xé nhỏ|vỡ nhỏ|bẻ nhỏ|rút ngắn|chia nhỏ","câu|kết|tiếp diễn"),("trình bày|mở ý|ý nhạc chính","phát triển|nối tiếp|tiếp diễn","câu|cấu trúc|hình thức"),("2 2 4","ô|sentence|câu|âm nhạc|nhịp"),("sentence|câu phát triển|phần tiếp diễn","fragment|mảnh|ngắn dần|nhắc lại|lặp lại|chia nhỏ|mô típ|motif|phân mảnh"),("lặp|nhắc lại|lặp lại|trình bày","ý nhạc|ý mở đầu|ý cơ bản|ý đầu|mô típ|motif","rút ngắn|phát triển|tiếp diễn|phân mảnh|chia nhỏ|dồn dập")],
    "The Period":[("hai câu|cặp câu|câu đầu","hỏi","trả lời|câu đáp|đáp lại"),("hai câu|cặp câu|tiền câu","hỏi và đáp|hỏi đáp|đối đáp|câu trả lời|kết sau|kết thứ hai"),("hai câu|cặp câu|câu sau|vế sau","kết chắc|kết dứt khoát hơn|kết mạnh hơn|kết yếu hơn|kết rõ hơn|kết trọn vẹn"),("tiền|tiền đề","hậu|hậu đề","câu nhạc|kiểu kết|nhạc|câu"),("kết yếu|kết lửng|câu hỏi|tiền đề","kết mạnh|kết rõ|câu trả lời|câu đáp|hậu đề|kết trọn")],
    "The Elision":[
        ("kết thúc|kết|cuối", "câu trước|đoạn trước|phần trước", "cũng là|đồng thời|trùng|chung", "bắt đầu|mở đầu|đầu câu|đầu đoạn"),
        ("hai câu|câu sau|câu kế|hai đoạn","chung|cùng một|trùng nhau|gối","nốt|điểm|ranh giới|hợp âm|phách"),("chấm hết|điểm kết|điểm dừng|kết thúc|nốt cuối","điểm xuất phát|điểm bắt đầu|khởi đầu|nốt đầu","câu|câu sau|đoạn sau|câu nhạc"),("cuối câu|hết câu|kết câu|kết thúc câu","đầu câu|mở câu|bắt đầu câu|điểm đầu","trùng|đồng thời|cũng là|chung|vừa|chồng")],
    "AABA Form":[("hai đoạn đầu|hai phần đầu","giống|lặp","đoạn ba|đoạn thứ ba|phần thứ ba","quay lại|trở về|giống đầu"),("hai đoạn|hai phần|hai lần|lặp lại","tương phản|bridge|cầu|đoạn khác|phần khác","quay về|quay lại|trở lại|trở về")],
    "Harmonically Closed and Open Sections":[("đoạn|phần","đóng|khép|mở","giọng khác|cùng giọng|khác giọng|đổi giọng"),("đoạn|phần","kết thúc|kết ở|dừng ở|khép|mở","chủ âm|hợp âm chủ|hòa thanh|hòa âm")],
    "Jazz Chord Basics":[
        ("jazz|hợp âm mở rộng", "maj|maj9|maj7", "chữ|ký hiệu|số chín|số 9|số 7"),
        ("jazz|hợp âm mở rộng","9 11 13|chín mười một mười ba","số|ký hiệu|tên|gọi"),("cmaj7|đô bảy trưởng|đô trưởng bảy","rê|d","thêm|mở rộng|chồng thêm"),("hợp âm|maj7|bảy trưởng","thêm chín|thêm 9|nốt 9|nốt chín|mở rộng|extension")],
    "Jazz Chord Voicings":[("jazz|hợp âm bảy","nốt ba|âm ba|bậc ba|nốt 3|âm 3","bảy|âm bảy|nốt 7","bè|xếp|chia|đặt|tay trái|tay phải"),("jazz|hợp âm mở rộng","tay trái|tay phải|hai tay","xếp|chia|phân bố|chơi|rải|dàn|trải|phân chia"),("open|close|closed|spread|drop 2","voicing|voicings","jazz|chord|hợp âm"),("jazz|maj7|hợp âm bảy",_VOICING,"quãng tám|mở|rộng|chuyển|đổi chỗ|khép|giãn")],
    "Song forms":[("bài hát|ca khúc|bài nhạc|bài pop|bản pop|bản nhạc","sơ đồ|các phần|thứ tự|bố trí|bố cục|hình thức|cấu trúc|các đoạn")],
    "Drop to silence":[
        ("nhạc|pop|nhạc cụ|phần đệm","im bặt|tắt hẳn|ngưng hẳn|ngắt hẳn|khoảng ngắt|im một nhịp","vào chorus|điệp khúc|vào hook|câu hát|đoạn sau"),
        ("nhạc|nhạc nền|nhạc đệm|cả bài","im hẳn|im lặng|dừng hẳn|ngưng|dừng lại","vào giọng|vào hát|vào hook|vào điệp khúc|giọng vào"),
        (_GAP,"nhạc|nhạc nền|nhạc đệm|trống|bè đệm","ca sĩ vào|vào lời|câu hát|bắt đầu hát|giọng vào|lời vào"),("bỏ|cắt|ngắt|dừng|im|bớt hẳn|ngừng","đệm|nhạc nền|nhạc cụ|nhạc","hook|điệp khúc|câu đầu|đầu câu|một thoáng|chuyển đoạn"),("im|ngắt|im lặng|nghỉ|lặng","trước hook|trước chorus|trước điệp khúc|ngay trước giọng"),(_GAP,"nhạc đệm|bè đệm|khoảng nghỉ|cả nhạc|tiếng trống|mọi nhạc cụ|phần đệm|tất cả","trước|vào hook|điệp khúc|chorus|câu hát")],
    "Vocal rhythm and pitch":[("khoảng cách|kéo dài|nhịp|thưa|dày","chữ hát|chữ trong lời|các chữ|từng chữ","điệp khúc|chorus|verse|phiên khúc"),("âm tiết|số chữ|ít chữ|nhiều chữ|mật độ lời","điệp khúc|hook|chorus","verse|phiên khúc|tương phản|lời"),("cao độ|nhịp điệu|tiết tấu|âm vực",_VOCAL,"điệp khúc|hook|chorus|verse|tương phản"),(_RHYTHM,_VOCAL,"tương phản|điệp khúc|khác|verse|chorus|hook|đối lập")],
    "What double tracking sounds like in popular music":[(_VOCAL,"thu giọng hai lần|thu hai lượt|hai lượt|nhân đôi cùng|nhân đôi file|nhân bản|nhân đôi track|thu chồng|hát thêm|bản sao|sao chép|copy|thu lại|hát lại|ghi lại|thu hai|hát hai|hai lần|hai take|thu thêm|chồng giọng")],
    "Say Yes":[("làm bè|hát bè|bè phụ|thêm bè|bè đệm|giọng phụ","che|lấn|đè|mờ|nuốt","hát chính|giọng chính|lời|giọng hát|lead"),("hát phụ|bè phụ|giọng phụ|bè hát","che|lấn|đè|mờ|khó nghe","lead|giọng chính|lời chính|lời hát"),
        ("backing|backing vocals|bè nền","lead|giọng chính|lời chính"),("bè phụ|bè nền|giọng đệm|hát bè|bè đệm|hòa giọng","lead|giọng|vocal|lời|chính|hát|giọng hát")],
    "What advice would you give to people mixing R&B":[
        (_RNB,_ROOM,"phụ âm|âm cuối|ca sĩ|người hát","nuốt|che|lấp|mờ|khó nghe"),
        (_VOCAL,"nhịp nhấn|backbeat|nhấn phách","reverb|vang|đuôi vang"),(_VOCAL,"vang|reverb|đuôi vang|hậu âm",_RNB)],
    "four possible voicings":[
        (_RNB,_CHORD,"gần nhau|sát nhau|chụm lại|khép lại","xa nhau|xa hơn|mở ra|giãn ra|rộng ra"),
        (_RNB,"chia nốt|xếp nốt|chia các nốt|xếp hợp âm|đổi cách xếp|trải nốt","tay trái|hai tay|tay phải|phím đàn|giữa các bè"),(_RNB,_VOICING,"hợp âm|chord|piano|đàn phím|hòa âm")],
    "How to write a bassline for trap":[("trap","bass|808|sub|bassline","đường|tạo|viết|nốt|cao độ|tiết tấu|theo|giai điệu|chạy")],
    "Mixing Your Trap Beat":[("trap","kick|trống cái","808|bass|sub","đập|rõ|nổi|tách|che|chìm"),("trap","sub|kick|808|bass","cân|mức|âm lượng|mix|trộn|chỉnh gain|to nhỏ")],
    "Time markers":[(_FL,"tên|cắm cờ|cờ|đánh dấu","dòng thời gian|thanh thời gian|đầu điệp khúc|đầu verse"),
        ("mở|nghe|so|căn|so sánh","hai bản xuất|2 bản xuất|hai bản render|hai bản mix","cùng một câu|cùng câu|cùng chỗ|đúng chỗ|cùng đoạn|cùng vị trí"),(_FL,"mốc|marker|làm dấu|đánh dấu|đặt tên|gắn tên|chia phần","đoạn|thời gian|intro|verse|điệp khúc|chorus|playlist")],
    "ADSR & Filtering":[("kick|trống","đuôi|tiếng ngân","dính vào|dính nhau|chồng lên|chồng nhau|đè nhau|gọn lại|ngắn lại"),
        ("kick|trống","đuôi|phần cuối|ngân dài","đè lên|chạm|tràn sang|lấn sang|cú sau|tiếng sau"),("sampler","release|bao âm lượng|tắt đi|nhả nốt|nhả phím|nhấc phím|buông phím|dứt|khi ngắt|độ ngân"),("sampler|sample|mẫu trống","đuôi|độ dài|kết thúc|ngắn|cắt|rút ngắn|tắt dần","kick|trống|bao âm|adsr|envelope|ngân")],
    "Parametric EQ":[
        ("eq|equalizer","bên trái|phía trái|vùng trầm|tần số thấp","cùng mức|cùng một mức|đồng đều|tăng cả|hạ cả"),
        ("eq|equalizer","dưới|thấp hơn|phía dưới|dải thấp|phần thấp|phần trầm|dải trầm|âm trầm","đều|đồng loạt|toàn bộ|shelf|kệ|cùng mức|hạ cả")],
    "Split mixer tracks":[("xuất|render|export","bè|kênh|âm thanh|track","riêng|từng|tách","khớp phách|cùng mốc|đồng bộ|thẳng hàng|khớp nhịp"),("xuất|render|export|tách","từng|riêng|mỗi|tách|hàng loạt","insert|mixer|kênh mixer|stem|track|các kênh")],
    "Mixer Audio Routing":[("đường giọng|đường hát|kênh giọng|bè hát|vocal|nhạc cụ","cùng dùng|dùng chung|cùng qua|chung một","reverb|hiệu ứng|vang|delay|bus"),("kênh|insert|track|bus","cùng|chung|cùng một|qua một","đường vang|reverb|đường gửi|hiệu ứng vang"),
        ("gửi|định tuyến|routing|route|send|dùng chung","insert|kênh|mixer|bus|track","reverb|vang|hiệu ứng|fx|chung|đường gửi|bus")],
    "Mixer Controls":[
        (_FL,"âm lượng|thanh trượt|fader|mức âm","chung|cùng|một","tách ra|độc lập|riêng biệt"),
        (_FL,"bass|kick|snare|piano|vocal","nhỏ|giảm|hạ|tăng|to hơn","như cũ|vẫn giữ|giữ nguyên|không đổi|không ảnh hưởng"),
        ("âm lượng|mức|volume|fader","riêng|độc lập|tách riêng","không ảnh hưởng|không bị ảnh hưởng|giữ nguyên|không thay đổi"),("mixer|insert","riêng|từng|độc lập|tách|một kênh|một insert","âm lượng|mức|to nhỏ|balance|fader|level|volume")],
    "Mixer · Mono vs Stereo":[("mixer|fl studio|fl","một kênh|1 kênh|một loa","nghe|thu về|gộp|kiểm tra"),(_DAW_MONO,"fl|fl studio|mixer|insert","kiểm tra|gộp|separation|nghe|nút nào")],
    "Start knob":[(_CHORD,"cách nhau|vào lệch|lệch thời điểm","từ thấp lên cao|từ cao xuống thấp|như đàn|gảy|quạt"),(_CHORD,"guitar|dây đàn","quạt|rải|lần lượt|quét|từng dây"),
        ("piano roll|fl studio|fl","rải|quét|quạt","guitar|cao xuống thấp|thấp lên cao"),("rải dây|quạt dây|guitar|đàn guitar","nốt|các âm","lệch|lần lượt|trước sau|rải"),(_CHORD,"vào lần lượt|lệch nhau|lần lượt|không cùng lúc|không cùng thời điểm|quạt dây|vuốt dây|rải|quét dây|như guitar")],
    "MIDI Settings · Input":[("fl|fl studio|midi","tín hiệu|nhận phím|đèn sáng|đã nhận","không nghe|không kêu|không phát|không có tiếng|im re"),
        ("midi|cổng midi|đèn midi|keyboard","im|không ra tiếng|không vào|không thấy|không lên|không xuất hiện","phím|đàn|input|cổng"),(_INSTRUMENT,"không ra âm|cắm|kết nối|nhận tín hiệu|không nghe|không nhận|không có âm|không phát tiếng|im lặng|không phản hồi|không lên tiếng","phím|chuột|midi|fl studio|fl|usb")],
    "Note recording filter":[(_INSTRUMENT,"thu|record|ghi","bỏ qua|không lưu|không ghi|lọc|sự kiện|núm|không có nốt")],
    "Fruity Delay 3 · Tempo Sync":[("echo|delay|tiếng lặp|tiếng vọng|tiếng dội","tốc độ|nhịp|phách|tempo|bpm","theo|bám|khớp|đồng bộ|sync|ăn với|đúng")],
    "Graph Editor":[("hi hat|hihat","vài cú|một số cú|mỗi cú|từng cú|vài tiếng|một số tiếng","nổi hơn|mạnh hơn|mạnh hẳn|nhẹ hơn|to hơn|to nhỏ"),
        ("channel rack|hi hat|hihat|mỗi bước|step sequencer","độ lớn|độ mạnh|mạnh nhẹ|xen kẽ|to nhẹ|lực|to nhỏ|nhấn nhá|velocity|lực nhấn")],
    "Audio Settings · Buffer Length":[("đàn|gõ phím|nhấn phím|bấm phím|đánh phím","một lúc|một thời điểm|một lát|đợi|chậm|sau đó|trễ","mới kêu|mới nghe|mới có tiếng|mới phát|mới vang"),
        ("buffer|bộ đệm|đệm âm thanh|asio","trễ|độ trễ|chậm|phản hồi|rè|giật|nổ|lách tách")],
    "The release envelope":[("thả tay|thả nốt|nhấc ngón|rời tay|buông nốt","đàn|phím|synth|nốt","còn vang|vẫn kêu|vẫn ngân|kéo dài|ngân dài|không tắt"),
        ("nhấc tay|thả phím|nhả tay|rời phím|buông phím|buông tay|nhả nốt|tắt nốt|nhả phím","đuôi|không ngắt|không tắt|yếu dần|tắt dần|còn kêu|còn vang|ngân|tắt|kéo dài")],
    "AudioBufferSourceNode · playbackRate":[(_WEB,_PLAY,"tăng tốc|nhanh|chậm lại|tốc độ|gấp đôi|phát chậm|cao độ")],
    "BiquadFilterNode · frequency":[(_WEB,"lọc|lọc thông thấp|lowpass|bộ lọc","tần số|cao|thấp|cutoff|cắt")],
    "DelayNode · delayTime":[(_WEB,"vọng|trễ|dội lại|echo time|lặp lại|độ trễ|tiếng lặp|tiếng nhại|tiếng dội|echo|delay")],
    "StereoPannerNode · pan":[(_WEB,"loa trái|loa phải|trái phải|trái qua phải|phải qua trái|trái sang phải|phải sang trái|tai trái|tai phải|bên trái|bên phải|vị trí stereo|pan|xoay âm|một bên|bên tai|kênh trái")],
    "GainNode · gain":[(_WEB,"âm lượng|biên độ phát|một nửa biên độ|to dần|nhỏ dần|mờ dần|fade out|fade in|tăng dần|mức âm|volume|gain|độ lớn")],
    "DynamicsCompressorNode · threshold":[(_WEB,"ngưỡng|nén|compressor|threshold|compression")],
    "ConvolverNode · buffer":[(_WEB,"phòng|tích chập|ir|reverb|đáp ứng xung")],
    "OscillatorNode · type":[(_WEB,"sine|square|triangle|sawtooth|hình sin|hình vuông|dao động|sóng sin|sóng vuông|sóng tam giác|sóng răng cưa|thành phần cơ bản|tần số cơ bản|oscillator")],
    "AnalyserNode · fftSize":[(_WEB,"phổ|độ phân giải|mức biên độ|theo tần số|fft|số điểm|cỡ cửa sổ|analyser")],
    "scipy.signal.welch":[("phổ|mật độ công suất|psd|năng lượng theo tần số","trung bình|chia đoạn|chồng lấn|chồng lên nhau|nhiều khung|nhiều đoạn|nhiều cửa sổ")],
    "scipy.signal.find_peaks":[("scipy|dò|tìm|phát hiện","đỉnh|đỉnh phụ|đỉnh nhô|cực đại","khoảng cách|độ cao|độ nổi|loại|lọc|ngưỡng|scipy")],
    "scipy.signal.resample_poly":[
        ("scipy|resample|đổi tần số lấy mẫu","khz|hz|sample rate","gập phổ|chồng phổ|aliasing|răng cưa"),
        ("đổi|chuyển|resample|resampling","sample rate|tần số lấy mẫu|tốc độ lấy mẫu","scipy|giữ|không đổi|lọc|tỉ lệ")],
    "numpy.hanning":[("làm mềm|hai đầu khung|rò|rò rỉ|loang|leakage","phổ|fft|tần số|cửa sổ")],
    "Discrete Fourier Transform · Implementation details":[("numpy|fft|dft|fourier","phổ hai phía|tần số âm|đối xứng|hai phía|phần ảo")],
    "librosa.beat.beat_track":[("librosa","phách|tempo|bpm|beat|nhịp")],
    "librosa.onset.onset_detect":[("librosa","vào nốt|đầu tiếng|đầu âm|đầu nốt|khởi đầu|bắt đầu|điểm tấn công|kiếm onset|onset|tiếng gõ")],
    "librosa.feature.rms":[("librosa","rms|năng lượng|mức tín hiệu|độ lớn")],
    "Normalize · Remove DC offset":[("audacity|dạng sóng|waveform","lệch|lệch tâm|dc|về tâm|thành phần một chiều|đường giữa|lệch khỏi|đường 0|trục 0|mốc không|vạch không|vạch 0|đường số không")],
    "Click Removal":[("audacity|bản thu|vinyl|đĩa than","lách tách|tách tách|tí tách|tiếng nổ lẻ|tiếng nổ nhỏ|tiếng tách|tiếng click|âm click")],
    "Recommendation BS.1770-5":[("chuẩn|khuyến nghị|phát sóng|đo|tiêu chuẩn","mức to|độ lớn chương trình|độ lớn cả chương trình|đỉnh giữa các mẫu|đỉnh giữa hai mẫu|lufs|đỉnh thật|đỉnh thực|đỉnh liên mẫu|đỉnh nội suy|true peak|dbtp|độ lớn tích hợp")],
}


@lru_cache(maxsize=1)
def definitions() -> dict[str,list[tuple[frozenset[str],...]]]:
    return {section:[tuple(frozenset(normalized(s) for s in slot.split("|")) for slot in alternative)
                     for alternative in alternatives]
            for section,alternatives in _GROUPS.items()}


def facets(query:str, *, daw: str="", genre: str="") -> dict[str,tuple[str,...]]:
    """Select the most specific non-overlapping combination of short phrases per topic."""
    # Keep literal Vietnamese words distinct from drum names and velocity.
    original=unicodedata.normalize("NFC",query[:500]).casefold()
    # Preserve grammatical cues that become drum names or anticipations
    # when Vietnamese tone marks are removed.
    # "Muốn học về" is a request, not a late hit ("muộn") or a drawing
    # command ("vẽ"). Keep a second, real timing or drawing cue in the task.
    task = re.sub(r"\bmuốn\b", "mong", original)
    # "Cả ba cùng dùng" counts participants. "Ba cung" measures an interval.
    task = re.sub(r"\b(?:cả ba cùng|ca ba cung)(?= (?:dùng|dung|qua|gửi|gui)\b)", "tất cả cùng", task)
    # "Thử" as a verb and "thứ" as chord quality collapse after folding.
    task = re.sub(r"\b(?:thử|thu(?= (?:thế nào|the nao|ra sao|lam sao)\b))\b", "trải nghiệm", task)
    # "bộ tiếng" denotes a sound set. Only "bỏ tiếng" is a mute action.
    task = re.sub(r"\bbộ tiếng\b", "kit", task)
    task = re.sub(r"\b(thay|doi|chon|mot) bo tieng(?= trong\b)", r"\1 kit", task)
    task = re.sub(r"\btrong (?:khi|lúc|luc)\b", "đồng thời", task)
    task = re.sub(r"\b(?:dồn|don(?= hon\b))\b", "dày lên", task)
    # A slice of audio is a noun. Folding it first would turn "lát"
    # and the Piano roll command "lật" into the same action.
    task = re.sub(r"\blát\b(?!\s+nữa\b)", "slice", task)
    if re.search(r"\b(?:slicer|loop|sample|vong trong)\b", task):
        task = re.sub(r"\b(cac|tung|nhieu|mot|moi) lat\b(?!\s+nua\b)", r"\1 slice", task)
    task=normalized(re.sub(r"\blúc\b(?!\s+(?:to|mạnh|nhỏ|yếu)\b)","thời điểm",task))
    # "Giải thích" asks for an explanation, not resolution of a dissonance.
    task = re.sub(r"\b(?:em|toi|minh) muon\b", " ", task)
    task = re.sub(r"\b(?:nguoi moi|moi bat dau|moi hoc)\b", " ", task)
    drawing = re.sub(r"\b(?:hoc|hoi|tim hieu|giai thich|tro|quay) ve\b(?! (?:duong|hinh|automation)\b)", " ", task)
    can_draw = bool(re.search(r"\bvẽ\b", original) or re.search(r"\bve\b", drawing))
    words=re.sub(r"\bgiai thich\b"," ",task).split()
    spans:dict[str,list[tuple[int,int]]]={}
    for start in range(len(words)):
        for end in range(start+1,min(start+6,len(words))+1):
            spans.setdefault(" ".join(words[start:end]),[]).append((start,end))
    # A selected workstation can satisfy only the dedicated software slot.
    # Every editing action must still occur in the learner's own words.
    host = {"FL Studio": _FL, "Ableton Live": _LIVE}.get(daw)
    host_slot = frozenset(normalized(s) for s in host.split("|")) if host else None
    style = _selected_style(genre, spans) if genre else ""
    exclude_hat = accented_non_drum(original)
    exclude_drum = "trong" in original.split() and "trống" not in original
    drum_word = re.search(r"\btrống\b", original) or re.search(
        r"\btrong\b(?! (?:fl|piano roll|playlist|channel rack|ban thu|graph editor)\b)", task
    )
    found={}
    for section,alternatives in definitions().items():
        for slots in alternatives:
            if host_slot == slots[0] and len(slots) > 1 and not slots[0].intersection(spans):
                slots = slots[1:]
            selected = section in _STYLE_GROUPS and style in slots[0]
            if selected:
                slots = slots[1:]
            if section == "Step offset · Shift" and not drum_word:
                slots = tuple(slot - {"trong"} for slot in slots)
            if section in {"Creating Automation Clips", "Parameters", "12.3.3 Shape"} and not can_draw:
                slots = tuple(slot - {"ve"} for slot in slots)
            if section in _STYLE_GROUPS or section == "Learning Music · Make basslines":
                # Preserve the difference between "trong" (in) and "trống" (drums).
                if exclude_drum:
                    slots = tuple(slot - {"trong"} for slot in slots)
                if exclude_hat:
                    slots = tuple(slot - {"hat"} for slot in slots)
            options=[slot.intersection(spans) for slot in slots]
            if not all(options):
                continue
            # At most four slots. For each order the earliest finishing match
            # leaves the largest remaining suffix, even for repeated words.
            matches=[]
            for order in permutations(options):
                end=0
                chosen=[]
                for choices in order:
                    candidate=min(((b,a,term) for term in choices for a,b in spans[term] if a>=end),
                                  default=None)
                    if candidate is None:
                        break
                    end,_,term=candidate
                    chosen.append(term)
                else:
                    matches.append((style, *chosen) if selected else tuple(chosen))
            if matches:
                found[section]=max(matches,key=lambda v:(sum(len(x.split()) for x in v),v))
                break
    # A fold-down check in the mixer can mention the sum of L and R
    # without asking to extract the Mid component of a stereo signal.
    if ("Mixer · Mono vs Stereo" in found and "mono" in spans
            and not {"mid", "side", "stereo shaper"}.intersection(spans)):
        found.pop("MID", None)
    if ("Parameters" in found and {"fader", "thanh truot", "can gat"}.intersection(spans)
            and {"giu", "ranh", "doc lap", "khong dung", "khong dong"}.intersection(spans)):
        found.pop("Creating Automation Clips", None)
    if "librosa.onset.onset_detect" in found and "librosa.beat.beat_track" in found:
        # A beat grid and note attacks need not coincide. Preserve which
        # signal the student explicitly excludes, even when it comes first.
        exclude = r"\b(?:khong|thay vi)(?: \w+){0,4} "
        attack = r"(?:dau not|dau tieng|dau am|diem tan cong|onset)\b"
        pulse = r"(?:bpm|tempo|nhip|phach|beat)\b"
        if re.search(exclude + attack, task):
            found.pop("librosa.onset.onset_detect")
        elif re.search(exclude + pulse, task) or (
            re.search(r"\b" + attack, task)
            and not {"bpm", "tempo", "beat track", "dem phach", "tim phach"}.intersection(spans)
        ):
            found.pop("librosa.beat.beat_track")
    if "Split mixer tracks" in found and not re.search(r"\b(?:xuat|render|export|tach)\b",action_words(original)):
        found.pop("Split mixer tracks")
    if "The 12-Bar Blues · 12.4" in found and {"vong", "dem o", "12 o", "muoi hai"}.intersection(spans):
        found.pop("Harmonic Rhythm", None)
    if "Durational Symbols" in found and {"dien", "bao nhieu", "may not"}.intersection(spans):
        found.pop("Time Signature", None)
    if ("Common Rhythmic Notation Errors" in found and
            {"nguoi doc", "ky am", "khuong", "doc nhac", "chep nhac"}.intersection(spans)):
        found.pop("Piano roll Articulate · Articulate", None)
    if ("Piano roll Glue · Glue contiguous" in found
            and not {"khuong", "ky am", "vach nhip", "dau noi", "dau luyen"}.intersection(spans)):
        found.pop("Dots and Ties", None)
    # A surface count of notes is not necessarily a vertical sonority.
    if "Passing Tones" in found or "Tuplets" in found:
        found.pop("Introduction to Triads", None)
    if "Subphrase" in found:
        found.pop("Phrase", None)
    if "Fragment" in found and {"giu duoi", "lay duoi", "cat duoi"}.intersection(spans):
        found.pop("The Sentence", None)
    # A sweep asks about how frequency varies over time, not what pitch is.
    if {"quet", "chirp", "sweep"}.intersection(spans):
        found.pop("Pitch", None)
    # The common tone held *across* chord changes is the subject here.
    # A question about the rate of change alone still selects harmonic rhythm.
    if "Pedal Point" in found and {"suot", "xuyen suot", "dung yen", "dung im", "giu nguyen"}.intersection(spans):
        found.pop("Harmonic Rhythm", None)
    # Repeated chord roots describe a progression, not a strum of one chord.
    if "The Circle of Fifths Progression" in found and {"goc hop am","cac goc"}.intersection(spans):
        found.pop("Start knob", None)
    if "Pedal Point" in found and not {"hat","vocal","ca si","giong hat"}.intersection(spans):
        found.pop("Vocal harmony · Anchor notes", None)
    if "Motive" in found and {"xuat hien lai","xuat hien nhieu"}.intersection(spans):
        found.pop("Fragment", None)
    if "AABA Form" in found and "hai doan dau" in spans:
        found.pop("ABAC Form", None)
    if "Arpeggiated Accompaniments" in found and "Block Chord Accompaniments" in found:
        # Compare the requested gesture with the one being replaced.
        before, contrast, after = normalized(original).partition(" thay vi ")
        if contrast:
            together = re.compile(r"\bcung (?:mot )?(?:luc|thoi diem)\b")
            if together.search(after) and not together.search(before):
                found.pop("Block Chord Accompaniments")
            elif together.search(before) and not together.search(after):
                found.pop("Arpeggiated Accompaniments")
    if "Modulations Without Pivot Chords" in found:
        found.pop("Modulations with Diatonic Pivot Chords", None)
    if "Piano roll Limit · Limit selector" in found and "key limiter" in spans:
        found.pop("LIMIT (Limiter Controls)", None)
    # Inversion asks for the resulting interval, while a sus chord
    # asks which tone replaces the third, even when written as a symbol.
    if "Inversion of Intervals Explained" in found:
        found.pop("Introduction to Intervals", None)
    if 'Simple "Sus" Chords' in found:
        found.pop("Lead-Sheet Symbols", None)
    if "Writing Secondary Dominants" in found:
        found.pop("Diatonic Chords in Minor", None)
    if "R&B pentatonic · Vocal phrasing" in found:
        found.pop("Major pentatonic · Five tones", None)
    # Distributing chord tones between voices is more specific than spelling them.
    # Improvising a line is a different task from deducing a scale
    # from a written chord extension or a specified upper voice.
    if ("Jazz Scales · 31.9" in found and "How to Determine Chord-Scale Relationships" in found
            and {"solo", "ung tac", "ngau hung"}.intersection(spans)):
        if {"mo rong", "not 13", "bac 13", "not 11", "not 9", "extension"}.intersection(spans):
            found.pop("Jazz Scales · 31.9")
        else:
            found.pop("How to Determine Chord-Scale Relationships")
    if "Jazz Chord Voicings" in found:
        found.pop("How to Write Jazz Chords", None)
    for topic in chord_topics(query[:500]):
        found[topic]=("chord notation",)
    if "Piano roll Glue · Glue contiguous" in found:
        if {"dau noi", "qua vach", "khuong nhac", "ky am", "duong cong"}.intersection(spans):
            found.pop("Piano roll Glue · Glue contiguous")
        elif {"cung hang", "piano roll", "pianoroll", "midi"}.intersection(spans):
            found.pop("Dots and Ties", None)
    if exclude_hat:
        found.pop("Graph Editor",None)
    return found
