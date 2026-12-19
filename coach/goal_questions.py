"""Offline first actions for FL Studio. No user text goes into citations."""
from dataclasses import dataclass
import re
import unicodedata

MANUAL = "https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/"


@dataclass(frozen=True)
class Action:
    intent: str
    answer: str
    check: str
    retry: str
    lesson: str | None = None
    pages: tuple[str, ...] = ()
    missing: str = ""

    @property
    def sources(self) -> tuple[str, ...]:
        return tuple(MANUAL + page + ".htm" for page in self.pages)


def words(query: str) -> str:
    raw = query.casefold().replace("đ", "d").replace("♯", "#").replace("♭", "b")
    plain = "".join(c for c in unicodedata.normalize("NFD", raw) if not unicodedata.combining(c))
    text = " ".join(re.findall(r"[a-g]#\d*|[^\W_]+", plain))
    text = re.sub(r"\b(?:k|ko|khong|hok)\b", "khong", text)
    return re.sub(r"\bhi\s*hat(s)?\b", "hihat", text)


def first_action(query: str, previous: str = "") -> Action | None:
    # Keep “đừng” distinct from “dùng” before removing Vietnamese accents.
    raw = unicodedata.normalize("NFC", query[:500].casefold())
    # “Thử xuất” asks to try exporting, not to record.
    raw = re.sub(r"\bthử\b", "try", raw)
    text = words(re.sub(r"\bđừng\b", "không", raw))
    requested = re.sub(
        r"\bkhong (?:(?:muon|can|phai|nen) )*(?:nhan ban|clone|copy|ghi|thu|record|export|xuat)\b(?! duoc\b)",
        " ", text,
    )
    verbs = set(requested.split())
    tokens = set(text.split())
    silent = any(s in text for s in ("mat tieng", "khong ra tieng", "khong co tieng",
                 "khong nghe", "im re", "khong keu", "khong phat", "no sound", "khong nhan"))
    midi = bool(tokens & {"midi", "keyboard", "controller"})
    mouse = bool(re.search(r"\bchuot (?:thi )?(?:van )?co tieng\b", text))
    if not text:
        return None
    if tokens & {"cham", "danh"} and any(verb in text for verb in ("cham bai", "danh gia ban", "cham ban")):
        return Action("grade", "Mở Chấm bài sản xuất và chọn mục tiêu trước khi nạp bản A.",
                      "So cùng đoạn với bản B và ghi lý do.", "Khi chưa có WAV, tải bộ mẫu A/B.",
                      missing="Chưa có bản thu và mục tiêu để kết luận.")
    if "pattern" in tokens and (tokens & {"them", "tao", "moi", "new", "clone", "nhan", "copy"} or
                                re.fullmatch(r"pattern \d+", text)):
        clone = bool(verbs & {"clone", "copy"}) or "nhan ban" in requested
        return Action("clone" if clone else "pattern",
            ("Chọn pattern gốc rồi dùng Patterns → Clone để nhân bản cả nốt." if clone else
             "Giữ Pattern 1. Nhấn F4 (Patterns → Find next empty), đặt tên và nhấn Enter. "
             "Nếu ô 2 đã dùng, FL chọn ô trống kế tiếp. Clone sẽ nhân bản cả nốt."),
            "Thêm một nốt, chọn pattern vừa tạo và dùng Draw trên Playlist. Phát SONG để kiểm tra vị trí.",
            "Phát riêng Pattern 1 ở PAT để xác nhận nốt cũ còn nguyên, rồi kiểm tra clip mới trong Playlist.",
            pages=("menu_patterns", "playlist"))
    if "808" in tokens and ("qua to" in text or "qua nho" in text) and ("dung tong" in text or "khong sai tong" in text):
        return Action("balance", "Giữ nguyên cao độ và thử đổi riêng fader 808.",
                      "So A/B với kick cùng phát.", "Thử nghe ở mức nhỏ.", "level_balance", ("mixer",))
    if "808" in tokens:
        if tokens & {"tong", "tone", "tuning", "tune", "pitch", "key", "gam", "not"} or "cao do" in text:
            return Action("tune_808", "Nghe riêng 808 ở phần ngân ổn định sau cú đánh, tránh đoạn trượt. So với nốt đích trong Piano roll.",
                "Giữ A, sửa một nốt ở B, phát cùng ô nhịp với hợp âm ở mức nghe tương đương.",
                "Thử một nốt dài không glide ở cùng nhạc cụ, đối chiếu với âm chuẩn rồi nghe lại trong mix.",
                "bass_808", ("pianoroll",), "Chỉ có bản mix thì chưa xác định được cao độ 808. Cần stem 808 riêng và nốt tham chiếu.")
        if tokens & {"to", "nho", "lon", "volume", "loud"}:
            return Action("balance", "Kiểm tra mức 808 ở Mixer khi kick cùng phát.",
                "Giữ A, đổi riêng fader 808 ở B rồi nghe cùng đoạn.", "So lại trên loa khác ở mức tương đương.",
                "level_balance", ("mixer",), "Cần nghe cùng kick trước khi kết luận về mức.")
        if len(tokens) <= 2:
            return Action("clarify", "Bạn muốn kiểm tra tông, âm lượng hay chỗ 808 trùng kick?",
                          "Chọn một vấn đề trước.", "Thử nhập “808 sai tông”.", missing="Chưa rõ mục tiêu.")
    if "hihat" in tokens and (tokens & {"roll", "trap", "chay", "rai", "chia"}):
        return Action("hat_roll", "Trong Piano roll của hi-hat, giữ nhịp đều ở A. Ở B, chia một nốt cuối phách thành hai nốt ngắn bằng nhau với Snap nhỏ hơn.",
            "Nghe lặp một ô với kick và snare, giữ nguyên tempo và lực đánh. Chọn bản dễ gõ theo.",
            "Chỉ chia một nốt, bỏ các nốt trùng và nghe chậm. Triplet có thể là chủ ý.", "groove", ("pianoroll",))
    if "snare" in tokens and tokens & {"sau", "tre", "cham", "late", "behind", "lech"}:
        return Action("pocket", "Giữ A đúng lưới, ở B đặt một nốt snare hơi sau phách trong Piano roll.",
            "Lặp cùng hai ô ở cùng tempo. Nghe với bass và hát theo. Trễ có thể là chủ ý.",
            "So điểm bắt đầu sample với lưới, thử tiếng có attack ngắn hơn trước khi dịch nốt.", "groove", ("pianoroll",))
    if re.search(r"\bchuot (?:(?:thi|cung|van) )*(?:khong (?:co tieng|nghe|keu|ra tieng)|im re|mat tieng)\b", text):
        return Action("mouse_silent", "Thử phát một WAV mẫu trong FL Studio. Bạn có nghe được mẫu không?",
            "Nếu mẫu phát được, chọn lại nhạc cụ và bấm một nốt bằng chuột trước khi thử phím MIDI.",
            "Nếu mẫu cũng im, quan sát mức tín hiệu trên Master và kiểm tra thiết bị đầu ra.",
            missing="Chưa xác định được âm thanh mất ở nhạc cụ hay ở đầu ra.")
    if midi and (silent or mouse or (previous in {"mouse", "midi_input"} and text in {"midi", "phim midi", "ban phim midi"})):
        return Action("midi_input", "Bấm phím và nhìn đèn MIDI. Nếu đèn không nháy, vào Options → MIDI settings → Input, chọn thiết bị và bật Enable.",
            "Nếu đèn nháy, chọn đúng kênh nhạc cụ trong Channel Rack. Bấm cùng nốt bằng chuột rồi bằng phím MIDI.",
            "Nếu đèn vẫn tắt, kiểm tra kết nối và quét lại thiết bị MIDI. Nếu sáng, thử một nhạc cụ khác.",
            pages=("envsettings_midi", "channelrack"), missing="Đèn MIDI có nháy khi bấm phím không?")
    if (silent or mouse) and "dau ra" not in text:
        return Action("mouse" if mouse else "clarify",
            "Chuột phát được tiếng. Bạn đang dùng phím MIDI phải không?" if mouse else
            "Bấm bằng chuột trên nhạc cụ có tiếng hay chỉ phím MIDI bị mất tiếng?",
            "Thử cùng một nốt.", "Nếu cả hai im lặng, phát WAV mẫu và kiểm tra thiết bị đầu ra.",
            missing="Cần phân biệt đầu vào MIDI với đường âm thanh.")
    exporting = bool(verbs & {"xuat", "export"})
    recording = bool(verbs & {"thu", "ghi", "record"})
    if midi and exporting and recording:
        return Action("clarify", "Bạn muốn ghi nốt từ bàn phím hay xuất các nốt có sẵn thành tệp MIDI?",
                      "Chọn một thao tác trước.", "Thử hỏi riêng về thu MIDI hoặc xuất MIDI.")
    if midi and exporting:
        return Action("midi_export", "Lưu bản sao dự án trước khi dùng Tools → Macros → Prepare for MIDI export.",
            "Xuất MIDI từ menu File → Export rồi mở lại để kiểm tra nốt.",
            "MIDI lưu dữ liệu nốt. Nếu muốn nghe đúng âm sắc, xuất WAV.", pages=("fformats_save_export",))
    if midi and recording:
        return Action("midi_record", "Chọn kênh nhạc cụ, bật Record để ghi nốt rồi bắt đầu phát và chơi thử.",
            "Dừng và kiểm tra nốt trong Piano roll.", "Kiểm tra đèn MIDI và Input → Enable.", "midi_edit",
            ("recording_scores", "envsettings_midi"))
    if "eq" in tokens and "2" in tokens:
        return Action("eq", "Mở Fruity Parametric EQ 2 trên kênh cần nghe.", "So bật và tắt ở cùng mức.",
                      "Thử trên một kênh riêng.", "eq", ("plugins/Fruity%20Parametric%20EQ%202",))
    return None
