"""Bilingual search vocabulary. Match whole terms, never turn an alias into a claim."""
from functools import lru_cache
import re

from .intent import fold

# Section labels are editorial metadata. Do not grant permissions or bypass revocations.
_TERMS = {
    "Project Data Folder · Store relative to the project file": "project data folder|thư mục dữ liệu dự án|thư mục bản thu|thư mục ghi âm|thư mục thu âm|thư mục dự án",
    "Find Clipping · Start Threshold": "find clipping|start threshold|stop threshold|chuỗi mẫu bị cắt|đánh dấu clipping",
    "Plot Spectrum · Size": "plot spectrum|size fft|kích thước fft trong audacity|độ phân giải phổ",
    "Quality Preferences · Conversion": "quality preferences|high quality conversion|high quality trong audacity|chuyển đổi khi xuất|chất lượng đổi tần số",
    "Sample Rates · Bandwidth": "băng thông âm thanh|bandwidth trong audacity|giới hạn nyquist|tần số lấy mẫu cho cd",
    "Advanced Mixing Options": "advanced mixing options|ánh xạ kênh đầu ra|output channels|định tuyến kênh xuất|từng kênh xuất",
    "Exporting multiple audio files · Split files based on": "split files based on|export multiple|xuất theo nhãn|tách bài theo nhãn",
    "Export Audio · Export Range": "export range|entire project|current selection|phạm vi xuất|xuất vùng chọn",
    "Metadata Tags Editor · Tag and Value fields": "metadata editor|metadata tags editor|tag and value|thẻ nghệ sĩ|thông tin nghệ sĩ",
    "Tonicization": "chủ âm tạm|chủ hóa|tonicization",
    "Writing Secondary Dominants": "át phụ|hợp âm át phụ|secondary dominant|viết át thứ cấp|Writing Secondary Dominants",
    "Irregular Resolutions of Secondary Chords": "át phụ đi chệch đích|giải quyết bất thường|át phụ giải lừa|irregular resolution|Irregular Resolutions of Secondary Chords",
    "Secondary Diminished Chords": "hợp âm giảm phụ|hợp âm dẫn phụ|secondary diminished|giảm dẫn vào|Secondary Diminished Chords",
    "The Neapolitan Chord": "hợp âm Napoli|hợp âm Neapolitan|Neapolitan sixth|hợp âm bậc hai giáng|The Neapolitan Chord",
    "Types of Augmented Sixth Chords": "hợp âm sáu tăng|hợp âm quãng sáu tăng|augmented sixth|sáu tăng kiểu Ý|Types of Augmented Sixth Chords",
    "Descending Chromatic Bass Lines": "bass đi xuống từng nửa cung|bass cromatic đi xuống|bass bán cung đi xuống|descending chromatic bass|Descending Chromatic Bass Lines",
    "Key Relationships": "giọng họ hàng gần|giọng gần nhau|quan hệ giữa các giọng|closely related keys|Key Relationships",
    "Modulations with Diatonic Pivot Chords": "hợp âm chung để chuyển giọng|hợp âm bản lề|diatonic pivot|chuyển giọng qua hợp âm chung|Modulations with Diatonic Pivot Chords",
    "How to Recognize a Key After a Modulation": "nhận ra giọng mới|tìm giọng mới sau chuyển điệu|xác định giọng sau chuyển giọng|recognize a key|How to Recognize a Key After a Modulation",
    "Modulations Without Pivot Chords": "chuyển giọng trực tiếp|nhảy thẳng sang giọng khác|không dùng hợp âm cầu nối|direct modulation|Modulations Without Pivot Chords",
    "The Fully Diminished Seventh as Pivot Chord": "chuyển giọng bằng hợp âm bảy giảm|bảy giảm đối xứng|fully diminished seventh as pivot|đổi tên nốt đồng âm|The Fully Diminished Seventh as Pivot Chord",
    "Exceptions Created by Harmonic Sequences": "chuỗi hòa âm lặp|tiến hành theo mô hình|harmonic sequence|ngoại lệ nối hợp âm|Exceptions Created by Harmonic Sequences",
    "Chord Symbol Specifics": "hợp âm 6 và 13|ghi hợp âm 6|ký hiệu hợp âm mở rộng|chord symbol specifics|C6 và C13",
    "Altered Dominant Seventh Chords": "G7alt|át biến âm|altered dominant|hợp âm 7alt|Altered Dominant Seventh Chords",
    "Pandiatonicism": "pandiatonicism|toàn âm giai tự nhiên|hòa âm tự do trong gam",
    "Quartal, Quintal, and Secundal Harmony": "chồng quãng bốn|chồng quãng năm|chồng quãng hai|quartal harmony|quintal harmony|secundal harmony|Quartal, Quintal, and Secundal Harmony",
    "Polychords": "đồng thời hai hợp âm ba|đa hợp âm|polychord|chồng hai hợp âm|Polychords",
    "Texture": "texture|số lớp và chuyển động|bề dày bè|kết cấu âm nhạc",
    "Chorale Texture": "đệm theo kiểu chorale|chorale texture|hòa âm từng nốt hát",
    "Arpeggiated Accompaniments": "rải hợp âm đệm|đệm rải|arpeggiated accompaniment|rải trên bass|Arpeggiated Accompaniments",
    "Block Chord Accompaniments": "đệm hợp âm theo khối|block chord accompaniment|tiết tấu một hai và|đệm hợp âm khối|Block Chord Accompaniments",
    "Afterbeats and Offbeats": "afterbeat|offbeat|hợp âm sau phách đầu|đệm giữa phách|Afterbeats and Offbeats",
    "The 3–2 Son Clave": "son clave|clave ba hai|clave 3 2|clave 2 3|The 3–2 Son Clave",
    "Distinctive Bass Lines": "bass riff|riff bass|đường trầm đặc trưng|mô típ bass lặp|Distinctive Bass Lines",
    "Standard Chord Progressions": "turnaround jazz|jazz turnaround|vòng iii vi ii V|vòng ba sáu hai năm|turnaround|Standard Chord Progressions",
    "How to Determine Chord-Scale Relationships": "chọn thang âm theo hợp âm|chord scale|quan hệ gam và hợp âm|chọn gam jazz|How to Determine Chord-Scale Relationships",
    "Harmonizing the Bebop Scale": "bebop trưởng|thang bebop|hòa âm bebop|bebop major|Harmonizing the Bebop Scale",
    "Incomplete Neighbor": "nốt láng giềng không đầy đủ|nốt thêu không trọn|incomplete neighbor",
    "Impressionism": "trường phái ấn tượng|nhạc ấn tượng|impressionism|hòa âm ấn tượng",
    "12.2.1 Arpeggiate": "midi arpeggiate|arpeggiate gate|arpeggiate rate",
    "12.2.5 LFO": "lfo transformation|pitch bend lfo|dao động mpe",
    "12.2.6 Ornament": "ornament transformation|grace notes position|flam velocity",
    "12.2.7 Quantize": "quantize midi tool|quantize amount trong live",
    "12.2.9 Span": "span transformation|span tenuto|legato trong span",
    "12.2.10 Strum": "strum transformation|strum position|strum low|strum high",
    "12.2.11 Time Warp": "time warp transformation|include note end|preserve time range",
    "12.2.12 Velocity Shaper": "velocity shaper|velocity shaper rotate",
    "12.3.1 Rhythm": "rhythm generator|rhythm midi tool|rhythm steps",
    "12.3.2 Seed": "seed generator|seed midi tool|seed voices",
    "12.3.3 Shape": "shape generator|shape midi tool|shape levels",
    "12.3.4 Stacks": "stacks generator|stacks midi tool|chord selector pad",
    "Beats · Physclips · beat frequency": "phách giao thoa|nhịp đập giao thoa|tần số phách|beat frequency|acoustic beats",
    "Chirp · Interpolation": "quét sin|sine sweep|quét tần số logarit|logarithmic chirp|linear chirp",
    "Noise · Pink noise": "nhiễu trắng|nhiễu hồng|pink noise|white noise",
    "Tone · Waveform": "sóng sin|sóng vuông|sine wave|square wave",
    "Tremolo · Frequency (Hz)": "hiệu ứng tremolo|rung âm lượng|tốc độ tremolo|tremolo rate",
    "Reverse · end of the audio": "phát ngược âm thanh|đảo ngược âm thanh|reverse audio|reverse cymbal",
    "Echo · Delay time (seconds)": "độ trễ tiếng vọng|khoảng cách tiếng vọng|echo delay time",
    "Wahwah · moving band-pass filter": "hiệu ứng wah|wah wah|auto wah|wahwah",
    "Distortion · Hard Clipping": "xén cứng|cắt ngọn cứng|hard clip|hard clipping",
    "Change Speed and Pitch · Speed Multiplier": "thay đổi tốc độ và cao độ|change speed and pitch|speed multiplier",
    "Q. How can I improve my vocal recordings?": "mix tai nghe cho ca sĩ|tỷ lệ giọng và nhạc trong tai|nhạc lấn trong tai|giọng chìm trong tai|vocal nhỏ trong tai nghe|giọng hát nhỏ trong tai nghe",
    "Hybrid themes": "chủ đề lai|hybrid theme|hybrid themes|dạng lai thứ nhất",
    'The "50s doo-wop" progression': "doo wop|ballad thập niên 50|ballad những năm 50",
    "Composing a first-species counterpoint": "đối âm loại một|đối âm loại 1|đối âm 1 1|first species counterpoint|counterpoint 1 1",
    "Composing a second-species counterpoint": "đối âm loại hai|đối âm loại 2|đối âm 2 1|second species counterpoint|counterpoint 2 1",
    "Composing a third-species counterpoint": "đối âm loại ba|đối âm loại 3|đối âm 4 1|third species counterpoint|counterpoint 4 1",
    "Composing a fourth-species counterpoint": "đối âm loại bốn|đối âm loại 4|fourth species counterpoint",
    "Compound period": "period kép|cặp câu kép|compound period|chu kỳ kép",
    "Compound Sentence": "sentence kép|compound sentence",
    "Syncopation in pop/rock music": "liên ba giả|fake triplets|nhịp 3 3 2|nhóm 3 3 2|gõ 3 3 2|đếm 3 3 2|3 3 2 trong nhạc|nhịp ba ba hai",
    "Pitch": "độ cao của âm|cao độ âm thanh|pitch perception|cao độ và tần số",
    "Notation": "dòng kẻ và khe|khe nhạc|vị trí nốt trên khuông|staff notation",
    "Accidentals": "dấu hóa bất thường|dấu hóa tạm thời|dấu bình|hủy dấu hóa|accidentals",
    "Analyzing Chords": "tìm gốc hợp âm|xác định gốc hợp âm|analyzing chords",
    "Form in pop/rock music – Formal functions": "đoạn bridge|đoạn cầu nối|song bridge",
    "Octave Registers": "octave registers|số chỉ quãng tám",
    "Enharmonic Notes": "enharmonic notes|đẳng âm|trùng phím",
    "Half Steps and Whole Steps": "half steps|whole steps|nửa cung và một cung",
    "Minor Key Signatures": "minor key signatures|hóa biểu giọng thứ",
    "Major Key Signatures": "major key signatures|hóa biểu trưởng",
    "Scale Degree Names": "scale degree names|tên bậc thang âm",
    "Roman Numerals of Diatonic Seventh Chords": "roman numerals of diatonic seventh chords",
    "Learning Music · Adding more notes": "nửa cung liên tiếp|bán cung liên tiếp|từng bán cung|từng nửa cung|thang bán cung|âm giai chromatic",
    "Learning Music · Modes": "chế độ dorian|âm giai dorian|thay đổi chủ âm|đổi nốt chủ",
    "Learning Music · 19-tone": "19 tone|19tone|19 tet|19tet|19 edo|19edo|19 âm đều|mười chín âm đều",
    "Learning Music · Whole tone": "thang toàn cung|thang âm toàn cung|các bước nguyên cung",
    "Learning Music · Octatonic": "thang bát âm|thang âm tám nốt|thang âm octatonic",
    "Learning Music · Pentatonic": "thang năm nốt|thang âm năm nốt|thang âm 5 âm|thang âm ngũ cung",
    "Learning Music · Beat and tempo": "gõ chân theo nhịp|phách đều đặn|xung nhịp nền",
    "Learning Music · Tempo and genre": "dòng nhạc theo tempo|bpm theo thể loại",
    "Learning Music · Backbeats": "phách 2 và 4|phách hai và bốn|phách thứ hai và thứ tư|phách thứ hai và phách thứ tư|phách thứ hai và thứ bốn",
    "Learning Music · Make melodies": "viết giai điệu|viết melody|viết câu melody|viết một câu melody",
    "Learning Music · Make basslines": "viết đường bass|viết bè bass|sáng tác bè trầm",
    "Learning Music · Ride variations": "dịch cả câu nhạc|dịch cả câu melody|dịch cả giai điệu",
    "Piano roll Snap to scale · Snap incoming MIDI": "snap pr notes|snap incoming midi|snap to scale",
    "Piano roll Chord Stamp · Chord Stamp": "chord stamp|đóng dấu hợp âm",
    "Slicex · Regions": "slicex|vùng cắt slicex",
    "Gross Beat · Time": "gross beat|gross beat time",
    "Playlist Slip · Slip Edit": "slip edit|playlist slip",
    "Piano roll Claw Machine · Trash every": "claw machine|trash every",
    "Channel Rack Loops · Loop step channels": "loop step channels|loop all channels",
    "Channel Swing Mix · Set swingmix for selected": "swing mix|set swingmix for selected",
    "Piano roll Glue · Glue contiguous": "glue contiguous|piano roll glue",
    "Piano roll Randomizer · Seed": "piano roll randomizer|levels seed",
    "Fruity Slicer · Slice": "fruity slicer|dump beat to piano roll|đưa lát âm lên piano roll",
    "Piano roll Flip · Flip Horizontally": "flip horizontally|flip vertically",
    "Piano roll Flam · Before": "flam tool|piano roll flam",
    "Pattern Layers · Split by channel": "split by channel|tách pattern theo kênh",
    "Automation Hold · Hold": "automation hold|automation nhảy bậc",
    "Transport · Pat/Song mode": "pat song mode|pat và song|chỉ phát pattern",
    "Project Time Signature · Set as time signature": "set as time signature|đổi số chỉ nhịp",
    "Piano roll Slide · Slide Toggle": "slide toggle|slide note|nốt slide|trượt cao độ",
    "Piano roll Transpose · Transpose one octave up": "transpose one octave up|transpose one octave down",
    "Channel Rack Groups · Group selected": "group selected|nhóm kênh trống",
    "Piano roll Ghost Channels · Ghost channels": "ghost channels|editable ghosts|nốt mờ",
    "Piano roll Chopper · Time Multiplier": "chop tool|piano roll chopper",
    "Piano roll Scale Levels · Multiply": "scale levels|piano roll multiply",
    "Piano roll Articulate · Articulate": "quick legato|piano roll legato",
    "Piano roll Limit · Limit selector": "piano roll limit|limit selector",
    "Piano roll Arpeggiator · Range pattern": "piano roll arpeggiator|range pattern",
    "Fruity Delay 3 · Tempo Sync": "echo sync|tempo sync delay|delay sync|đồng bộ tiếng lặp",
    "Standing waves on strings": "sóng dừng|sóng đứng|phím 12|phím mười hai|nút sóng|chiều dài dây đàn",
    "Inharmonicity in stiff strings": "bồi âm không đều|bồi âm bị lệch|đỉnh phổ dây|sai lệch hài|inharmonic partials",
    "port · half-time": "port trong csound|trượt nốt csound|portamento csound",
    "Pan2 · equal power": "equal power panner|pan trong supercollider",
    "CombN · decaytime": "độ trễ combn|comb trong supercollider",
    "Introduction to Intervals": "quãng nhạc|tên quãng|quãng ba trưởng|quãng ba thứ|quãng sáu|quãng đơn|major third|minor third|đếm quãng|độ rộng quãng",
    "Appoggiatura": "appoggiatura|nốt tựa|âm tựa|nhảy vào giải liền|nốt dựa",
    "Escape Tone": "escape tone|nốt thoát|âm thoát|nốt lánh|âm lánh",
    "AABA Form": "aaba|a a b a|dạng aaba",
    "ABAC Form": "abac|a b a c|dạng abac",
    "Harmonically Closed and Open Sections": "harmonically open|harmonically closed|khép về hòa âm|mở về hòa âm|đoạn khép|đoạn mở về hòa âm|đóng về hòa âm",
    "How to Analyze Jazz Chords": "phân tích hợp âm jazz|tên hợp âm jazz|nhận diện hợp âm jazz|thiếu nốt gốc|thiếu gốc|bass chưa rõ|analyze jazz chords",
    "CHVRCHES": "chvrches|bury it",
    "Award Tour · hooks": "hip hop hook|hook trong nhạc rap|rap hook",
    "Bury It · synthpop": "synthpop chorus|điệp khúc synthpop|synth pop chorus",
    "Get Up, Stand Up · skank rhythm": "reggae skank|đệm đảo phách reggae|reggae offbeats",
    "Good Life · intricate rhythm": "short techno bass|tiếng bass techno|techno bassline",
    "Under Mi Sleng Teng · three repeated patterns": "dancehall bassline|bè trầm dancehall|sleng teng",
    "Never Tell You · empty space": "dub techno bassline|bè trầm dub techno|dub techno space",
    "Ni - Ten - Ichi - Ryu · textural density": "drum and bass arrangement|bố cục dnb|mật độ trống dnb",
    "Song forms": "song form|song forms|cấu trúc bài hát|hình thức bài hát|bố cục bài hát|sắp xếp các pattern",
    "Time markers": "time marker|time markers|đặt marker|mốc playlist|mốc thời gian trên playlist|đánh dấu đoạn|đặt tên đoạn",
    "p. 64": "cách đặt trọng âm|trọng âm các bè|trọng âm neo soul|neo soul groove|groove neo soul",
    "ADSR & Filtering": "đuôi kick|đuôi sample|sampler adsr|adsr sampler|đường bao sampler",
    "Parametric EQ": "low shelf|kệ thấp|lọc kệ trầm|low shelving",
    "Split mixer tracks": "split mixer tracks|split mixer track|xuất từng insert|xuất từng kênh mixer|xuất stem|render stem|render từng track",
    "Creating Automation Clips": "automation clips|tự động hóa tham số|đường automation|vẽ automation",
    "four possible voicings": "voicings|đổi cách xếp bè|bố trí bè|đổi vị trí các bè|nhân đôi một nốt",
    "MID": "stereo shaper|phần mid|tổng hai kênh|trung bình hai kênh",
    "30.40 Utility": "ableton utility|live utility|utility mono|bass mono",
    "Audio Clip Crossfade · Create crossfade": "create crossfade|nối hai audio clip|crossfade hai clip",
    "Audio Clip Stretch · Stretch clips": "stretch clips|co giãn audio clip|kéo giãn clip",
    "Step retrigger · Rep": "rep trong graph editor|hi hat roll|lặp trong một bước|chẻ một bước|đánh dồn một bước|chia nhỏ một step",
    "Step offset · Shift": "shift một bước|đẩy trễ một bước|dời riêng một cú|shift trong graph editor|làm trễ một step",
    "Swing note overlap · Truncate": "truncate swing notes|swing dính nốt|swing chồng nốt|ngắt nốt swing|truncate swing",
    "Loop variation · Burn to pattern": "burn to pattern|burn selected channels|bước lặp thành bước thật|sửa riêng lần lặp|biến bước mờ",
    "Channel offset · Time Shift": "shift cả kênh|dời cả hàng trống|làm trễ cả kênh|trễ cả hàng|channel time shift",
    "Channel gate · Gate": "time gate|giới hạn độ dài nốt|gate của kênh|chặn nốt quá dài|rút nốt dài",
    "Hat choke · Cut Groups": "cut by|cut groups|hat đóng ngắt hat mở|ngắt open hat|cắt đuôi hi hat",
    "Channel arpeggio rate · Time": "arpeggiator time|tốc độ rải|rải nhanh hơn|nhịp rải hợp âm|thời gian giữa nốt rải",
    "Quantizer window · Sensitivity": "quantize sensitivity|độ nhạy quantize|chỉ căn nốt gần lưới|phạm vi bắt lưới|quantizer sensitivity",
    "Quantizer note ends · Leave duration": "leave duration|leave end time|giữ độ dài khi quantize|giữ đuôi nốt khi căn|quantize end time",
    "FPC layer accents · Velocity Range": "fpc velocity range|chia lớp theo lực|mẫu theo lực đánh|đổi mẫu theo velocity|velocity split fpc",
    "FPC repeated hits · Cycle": "fpc round robin|cycle trong fpc|luân phiên mẫu trống|thay phiên sample|round robin trên pad",
    "NewTime first beat · Downbeat Marker": "downbeat marker|newtime phách đầu|đặt phách một|đánh dấu đầu ô nhịp|căn đầu ô nhịp",
    "NewTime local edit · Warp Marker": "warp marker|newtime sửa một cú|kéo một cú trong bản thu|dời một điểm audio|sửa riêng một tiếng trống",
    "NewTime groove transfer · Groove pattern": "load groove pattern|newtime groove|groove knob|áp nhịp nhún lên audio|groove marker",
    "NewTime grouped shift · Shift Markers": "shift marker|newtime shift|dời nhóm mốc|đẩy nhiều cú cùng lúc|dịch nhóm marker",
    "NewTone single pitch · Fine tune": "fine tune pitch|newtone chỉnh một nốt|vi chỉnh cao độ|nâng vài cent|chỉnh riêng một nốt hát",
    "NewTone glide · Transition": "newtone transition|nối hai nốt hát|chuyển nốt bị gắt|luyến giữa hai nốt|tốc độ chuyển nốt",
    "NewTone vowel colour · Formant": "formant trong newtone|đổi màu nguyên âm|đổi màu giọng|formant newtone|cộng hưởng nguyên âm",
    "NewTone note split · Cut mode": "cut mode newtone|tách nốt hát|hai nốt thành một nốt|tách một khối nốt|newtone cắt nốt",
    "NewTone note timing · Note edges": "mép nốt newtone|dời đầu chữ|chỉnh đuôi chữ|ranh giới hai chữ|rút ngắn chữ hát",
    "NewTone vocal transcription · Send to piano roll": "newtone sang midi|giọng hát thành midi|hát thành nốt|ngân nga ra piano roll|send score newtone",
    "Pitcher tracking floor · Minimum Frequency": "minimum frequency pitcher|pitcher min|ngưỡng thấp nhất pitcher|bắt nhầm tiếng trầm|giới hạn dò cao độ",
    "Pitcher target notes · Notes": "pitcher key|scale trong pitcher|pitcher sai gam|chọn gam cho pitcher|nốt ngoài gam|tắt nốt trong pitcher",
    "Pitcher note exception · Bypass": "bypass một nốt|bỏ sửa một nốt|giữ nguyên nốt luyến|bypass từng nốt|vùng bypass pitcher",
    "Pitcher harmony input · Harmonize": "pitcher harmonize|hát bè bằng pitcher|tạo bè bằng midi|điều khiển pitcher|midi out cho pitcher",
    "Pitcher reference channel · REF": "pitcher ref|pitch reference|kênh tham chiếu pitcher|pitcher độc lập hai kênh|pitcher stereo",
    "Melodic variation · Pitch": "biến tấu đuôi câu|đổi đuôi mô típ|giữ nét gốc|đổi một nốt cuối|biến thể giai điệu",
    "Lyric imagery · Senses": "lời bài hát chung chung|hình ảnh cho lời|viết lời cụ thể|lời hát trừu tượng|kể bằng hình ảnh",
    "Lyric rhyme · End patterns": "sơ đồ vần|gieo vần chéo|vần aabb|vần abab|đổi kiểu gieo vần",
    "Song ideas · Starting point": "gom ý tưởng bài hát|kho ý tưởng nhạc|bí ý tưởng bài hát|bắt đầu từ tiêu đề|lưu ý tưởng sáng tác",
    "Song revision · Editing": "biên tập bài hát|cắt lời thừa|sửa bản nháp bài hát|bỏ câu thừa|viết lại lời bài hát",
    "Verse space · Accompaniment": "chừa chỗ cho lời verse|chừa khoảng cho giọng|verse quá nhiều lớp|đệm chen lời|nhạc lấn câu hát",
    "Word painting · Contour": "word painting|vẽ lời bằng nhạc|giai điệu theo nghĩa của từ|diễn tả lời bằng nốt|nhạc minh họa lời",
    "Repeated note · Hook": "hook một nốt|giai điệu một nốt|lặp một cao độ|chỉ dùng một nốt|điệp khúc một nốt",
    "Chorus recall · Hook line": "điệp khúc dễ nhớ|viết chorus|câu chốt điệp khúc|hook khó nhớ|câu móc điệp khúc",
    "Melodic duration · Length": "ngắt dài ngắn|giai điệu đều đều|đổi trường độ giai điệu|độ dài câu melody|nốt dài ngắn xen kẽ",
    "Bridge lyric · Perspective": "viết lời bridge|lời đoạn cầu|bridge kể gì|đổi góc kể|ca từ bridge",
    "Vocal harmony · Anchor notes": "viết bè theo hợp âm|nốt trụ bè hát|bè phụ sai hợp âm|nốt neo của bè|viết bè cho giai điệu",
    "Major pentatonic · Five tones": "viết giai điệu ngũ cung|ngũ cung trưởng|thang năm âm|pentatonic major|major pentatonic",
    "Single loop · Contrast": "viết bài từ một loop|chỉ một vòng lặp|sáng tác trên một loop|loop làm nền bài hát",
    "Melody first · Humming": "ngân trước khi viết|ngân giai điệu|bắt đầu bằng giai điệu|nghĩ melody không cần đàn|ngân trước hợp âm",
    "Timbre first · One shot": "sáng tác từ âm sắc|viết từ one shot|bắt đầu bằng âm thanh|lấy tiếng gõ làm ý nhạc",
    "Timed writing · Sketch": "sáng tác có giới hạn thời gian|viết nhạc trong mười phút|phác bài nhanh|ngồi sửa mãi|hay bỏ dở bài",
    "R&B pentatonic · Vocal phrasing": "ngũ cung rnb|rnb pentatonic|r&b năm nốt|giai điệu rnb",
    "Atlanta trap · Hat subdivision": "hat trap atlanta|hi hat bộ ba trap|trap triplet|hat chia ba",
    "Trap keys · Inversion": "đảo hợp âm trap|đảo thế trap|hợp âm trap|trap chord inversion",
    "Pop topline · Voice memo": "topline pop|giai điệu hát pop|pop topline|viết topline",
    "K-pop lead · Stutter": "kpop stutter|k pop cắt lead|kpop lặp tiếng|lead kpop",
    "Future beats · Found texture": "texture future beats|future beats âm nền|future beats texture|lớp nền future beats",
    "Jersey club · Tresillo": "jersey club|nhịp jersey|kick jersey|tresillo jersey",
    "Lo-fi hip hop · Loose hats": "lofi hip hop|hat lo fi|lofi lệch nhịp|lo fi hip hop",
    "Jungle break · Displaced snare": "trống jungle|jungle break|snare jungle|jungle drum",
    "Drill pulse · Half time": "drill snare|snare drill|trống drill|clap drill",
    "Drum and bass · Filter motion": "bass dnb|bass drum and bass|dnb bass|bass drum n bass",
    "Reggaeton · Cumbia bass": "bass reggaeton|reggaeton bass|bass cumbia|cumbia bass",
    "Tech house · Passing tone": "bass tech house|tech house bass|bass techhouse|techhouse bass",
    "Techno pluck · Sixteenths": "bass techno|techno bass|pluck techno|techno móc kép",
    "Dubstep edit · Bass phrases": "bass dubstep|dubstep bass|cắt bass dubstep|đảo câu dubstep",
    "Mapping formula · Mapping formula": "đảo chiều núm|inverted mapping|mapping formula",
    "Project Timebase · Timebase (PPQ)": "timebase ppq|độ phân giải thời gian|độ phân giải ppq",
    "File Settings · Backup (Autosave)": "tự lưu dự án|revert to last autosave|khôi phục dự án",
    "Pitcher · Speed": "correction speed|tốc độ sửa giọng|vuốt giữa hai nốt",
    "Browser extra search folders · Browser extra search folders": "thư mục sample|browser extra search folders|thư mục tìm kiếm",
    "How to Record and Mix Vocals · pop filter": "màng lọc âm bật|pop filter|âm bật hơi|tiếng phụp",
    "Mixer Polarity · Invert phase": "invert phase|đảo cực tính|đảo dấu sóng",
    "Mixer Stereo Routing · Swap channels": "swap channels|đổi hai kênh loa|hoán đổi trái phải",
    "Playlist Clip Mute · Mute": "mute clip|mute từng clip|tắt riêng một clip",
    "Playlist Song Loop · Song loop": "song loop|lặp bỏ qua intro|lặp từ điệp khúc",
    "Fruity Limiter Sidechain · Sidechain to this track": "fruity limiter sidechain|sidechain kick|bass né kick|bass nhường kick",
    "Fruity Limiter Knee · KNEE": "knee mềm|knee cứng|knee trong fruity limiter",
    "Parametric EQ 2 Audition · Band solo on shift": "solo band|solo một band|nghe riêng dải|band solo on shift",
    "Parametric EQ 2 Slope · Filter Slope": "filter slope|độ dốc bộ lọc|gentle và steep|steep và gentle",
    "Parametric EQ 2 Bandwidth · BW": "thu hẹp band|chỉnh bw|độ rộng band|bề rộng band",
    "Reeverb 2 Low Cut · L.CUT": "lọc trầm tiếng vang|cắt trầm của reverb|đuôi vang bị đục",
    "Reeverb 2 Predelay · DELAY": "khoảng trễ tiếng vang|tách đầu âm khỏi vang",
    "Reeverb 2 Stereo Field · SEP": "thu hẹp tiếng vang|mở rộng tiếng vang|độ rộng phần vang",
    "Delay 3 Ping Pong · Ping pong": "delay qua lại|ping pong|tiếng vọng đổi bên",
    "Delay 3 Feedback Filter · Feedback Cutoff": "lọc trong feedback|filter trong feedback|tiếng lặp tối dần",
    "Mixer Automation Timing · Compensate automations": "compensate automations|automation bị trễ|bù trễ automation",
    "Fruity Parametric EQ 2": "peq2|peq 2|parametric eq 2|fruity eq 2|eq2|eq 2",
    "Operator": "ableton operator|operator ableton|operator live",
    "Simpler": "ableton simpler|simpler ableton|simpler live",
    "Mixer · Mono vs Stereo": "stereo separation|mono trên mixer|gộp mono mixer|thu hẹp stereo",
    "Mixer Audio Routing": "mixer routing|audio routing|đường gửi|định tuyến mixer|route to this track|bus hiệu ứng",
    "Audio Settings · Buffer Length": "buffer length|asio panel|độ dài buffer|cỡ đệm|kích thước bộ đệm",
    "Jazz Scales · 31.9": "jazz scale|jazz scales|gam jazz|thang âm jazz|âm giai jazz",
    "BiquadFilterNode · frequency": "biquadfilternode|biquad filter|lọc thông thấp web audio",
    "DynamicsCompressorNode · threshold": "dynamicscompressornode|dynamics compressor|nén web audio",
    "DelayNode · delayTime": "delaynode|delaytime|delay node|tiếng trễ web audio",
    "StereoPannerNode · pan": "stereopannernode|stereo panner|pan web audio",
    "GainNode · gain": "gainnode|gain node|gain web audio",
    "OscillatorNode · type": "oscillatornode|oscillator node|sóng sin và sóng vuông",
    "AnalyserNode · fftSize": "analysernode|analyzernode|fftsize|fft size|cỡ fft|kích thước fft",
    "ConvolverNode · buffer": "convolvernode|convolver node|đáp ứng xung|impulse response|tích chập web audio",
    "AudioBufferSourceNode · playbackRate": "audiobuffersourcenode|playbackrate|playback rate|tốc độ phát bộ đệm",
    "Find next empty": "find next empty|tạo pattern trống|pattern mới|mẫu trống kế tiếp",
    "MIDI note": "ánh xạ pad|mapping pad|pad mapping|fpc midi|pad fpc",
    "MIDI": "xuất midi|export midi|midi export|xuất tệp midi",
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
    "Melodic Alteration": "melodic alteration|biến tấu đuôi câu|biến thể|biến đổi giai điệu",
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
    "scipy.signal.resample_poly": "resample poly|resampling|đa pha|đổi tần số lấy mẫu",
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
    # Named forms may cite a period as a comparison, and a progression
    # can be played in any key. Keep the more general lesson available.
    if section=="The Period" and concepts & {"chu de lai","hybrid theme","hybrid themes","dang lai thu nhat"}:
        return -16
    if section == "The Sentence" and "cau phat trien kep" in concepts:
        return -20
    if section == "The Circle of Fifths Progression" and "vong quang nam thu" in concepts:
        return -16
    if section in {"Diatonic Chords in Major","Diatonic Chords in Minor"} and "doo wop" in concepts:
        return -10
    if "hop am" in concepts or "chord" in concepts:
        if section=="Minor Scales":
            return -20
        if section=="The Major Scale":
            return -12
    if section=="Start knob" and concepts & {"quang tam","quang 8","octave"}:
        return -18
    if section=="Introduction to Seventh Chords" and concepts & {"voicing","be mo","jazz","extension"}:
        return -10
    if section=="How to Analyze Jazz Chords" and "jazz" in concepts and concepts & {
        "khong phai goc","khong phai am goc","khac goc","thieu goc","thieu not goc","bo goc",
    }:
        # Bass/root ambiguity requires analysis before reading a written symbol.
        return 20
    if section=="Introduction to Triads" and concepts & {"tung bac","tren moi bac","moi bac"}:
        return -14
    if section=="Introduction to Triads" and concepts & {"xuong thap nhat","o bass","xuong bass","xuong duoi cung","the dao"}:
        return -14
    if section=="The Sentence" and concepts & {"lay duoi","lay dau","tach duoi","lap rieng","trich mot phan"}:
        return -14
    if section=="Fragment" and concepts & {"sentence","cau phat trien","tiep dien"}:
        return -12
    if section=="Motive" and concepts & {"fragment","bien doi","bien the","manh"}:
        return -12
    if section=="Phrase" and concepts & {"elision","subphrase","chong nhau","chia cau"}:
        return -12
    if section=="Verse-Chorus Form · 12.1" and concepts & {"tuong phan","nhip hat","intro","playlist"}:
        return -9
    if section=="Verse-Chorus Form · 12.1" and concepts & {"hip hop","hiphop","rap","bury it","chvrches"}:
        return -12
    if section=="CHVRCHES" and concepts & {"chvrches","bury it"}:
        return 5
    if section=="DelayNode · delayTime" and concepts & {"ir","impulse response","dap ung xung"}:
        return -12
    if section=="The release envelope" and concepts & {"sampler","fl sampler"}:
        return -12
    if section=="librosa.onset.onset_detect" and concepts & {"nhip deu","phach deu","beat tracking"}:
        return -15
    if section=="Mixer Controls" and concepts & {"ve gain","tu dong hoa","plugin rieng","automation"}:
        return -15
    return 0
