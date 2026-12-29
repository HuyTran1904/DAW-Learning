"""Focused FL Studio guidance issued only after the shared safety gate."""
from dataclasses import dataclass
from pathlib import Path
import re
import sqlite3

from coach import knowledge as kb, graph12
from coach.clauses14 import normalized
from coach.procedures13 import rows_for
from .mix_coach import Advice, Question, clarify
from .turn36 import Conversation


@dataclass(frozen=True)
class Guide:
    chapter: str
    summary: str
    step: str
    why: str
    check: str
    subject: str = "other"


SELECT=Guide("edit","Bỏ chọn nốt mà vẫn giữ phần vừa viết",
    "Trong Piano roll, giữ Ctrl và nhấp vào vùng trống trên lưới, rồi thả Ctrl. "
    "Bạn cũng có thể nhấn Ctrl+D để bỏ chọn.",
    "Ctrl+A chọn tất cả nốt. Nhấp trái khi không giữ Ctrl có thể thêm nốt trong chế độ Draw.",
    "Vùng sáng phải biến mất. So với bản gốc để kiểm số nốt, vị trí và độ dài không đổi.", "clear")
INPUT=Guide("midi","Tách đường vào MIDI khỏi đường phát âm thanh",
    "Ở Options → MIDI Settings → Input, chọn đúng tên đàn ngoài và bật Enable. Khi bấm một phím trên đàn, đèn MIDI activity có nháy không?",
    "Chuột phát được tiếng cho thấy kênh đó có thể phát âm. Đèn chỉ cho biết có dữ liệu đến, kể cả dữ liệu núm xoay.",
    "Nếu đèn im, kiểm tra cáp và xem tên thiết bị đã xuất hiện chưa. Nếu đèn nháy, chọn đúng kênh nhạc cụ trong Channel Rack rồi so cùng nốt với phím ảo. Kiểm tra vùng phím và kênh nhận MIDI.")
CAPTURE=Guide("record","Ghi phần sắp chơi thành nốt MIDI",
    "Chọn đúng kênh nhạc cụ và một Pattern trống. Nhấp phải Record, bật Notes. Bật Record, bấm Play, chơi một ô rồi Stop.",
    "Notes ghi sự kiện nốt để bạn sửa tiếp. Phần âm thanh nghe được còn tùy nhạc cụ.",
    "Mở Piano roll của chính kênh và Pattern đó. Đếm số nốt và phát lại khi đã tắt Record. Lưu project sau khi kiểm tra.")
RECOVER=Guide("score-log","Tìm lại nốt vừa đàn khi chưa bật ghi",
    "Chọn Pattern trống và đúng kênh nhạc cụ. Vào Tools → Dump score log to selected pattern, chọn khoảng vừa chơi nếu có.",
    "Chỉ lấy lại được sự kiện nốt FL đã nhận từ bộ điều khiển hoặc bàn phím gõ nốt và còn trong bộ đệm. Giọng thu qua micro không nằm trong bộ đệm này.",
    "Xem Piano roll đúng kênh trong Pattern vừa chọn, kiểm tra đầu và cuối câu rồi nghe lại trước khi cắt phần thừa.", "recover")
SAVE=Guide("zip","Giữ project để chỉnh tiếp",
    "Kiểm các nốt trong Piano roll đúng kênh và Pattern. Dùng File → Save as, đặt tên mới và chọn FL Studio project (.FLP). Nếu dùng Trial, xuất thêm WAV trước khi đóng.",
    "FLP lưu bố cục và nốt, mẫu âm bên ngoài vẫn cần có trên máy. Bản Trial thông thường cho lưu nhưng chưa mở lại được project đã lưu nếu chưa mở khóa.",
    "Kiểm tên và thư mục tệp. Với bản đã mở khóa, mở bản sao và nghe lại đúng Pattern.")
TONE=Guide("sampler","Hi-hat sắc ở đầu hay đuôi tiếng?",
    "Tạo bản sao, giữ nguyên nốt. Thử A/B với một mẫu hi-hat mềm hơn ở cùng mức nghe. Nếu chỉ phần đuôi gây rát, quay lại mẫu cũ và thử rút đuôi trong Sampler.",
    "Hai mẫu có thể khác độ sáng dù to ngang nhau. Đây là lựa chọn âm sắc, chưa có bản thu để kết luận.",
    "Đảo thứ tự A/B trong cả nhịp trống. Nghe xem phụ âm giọng hát có rõ hơn mà nhịp vẫn dễ theo không.", "tone")
LEVEL=Guide("balance","Tách âm lượng khỏi âm sắc hi-hat",
    "Trên bản sao, tăng nhẹ gain (mức tín hiệu) của riêng hi-hat trong Mixer, giữ phần còn lại. Nghe cả nhịp và kiểm tra dư địa đỉnh.",
    "Nếu chỉ cần nâng mức để nghe rõ, giữ mẫu cũ. Nếu vẫn bị che, hoàn lại gain rồi thử mẫu khác.",
    "So hai mẫu A/B ở cùng mức nghe để xét âm sắc. Đổi thứ tự và kiểm tra tiếng có còn nổi khi giọng hát vào không.")


def choose(words: str, subject: str) -> Guide | None:
    def has(expr: str) -> bool:
        return bool(re.search(r"\b(?:"+expr+r")\b",words))
    if subject=="compose" and re.fullmatch(
            r"(?:lam sao |cach |em muon )?mo (?:cua so )?piano ?roll(?: the nao| ra sao| nhu the nao)?",words.strip(" !?.")):
        return Guide("piano","Mở Piano roll của nhạc cụ đã chọn.",
            "Trong Channel Rack, chọn kênh nhạc cụ rồi nhấn F7 để mở Piano roll.",
            "Cửa sổ này hiển thị nốt của kênh đang chọn.",
            "Kiểm tên kênh trên thanh tiêu đề rồi nghe một nốt. Vòng trước vẫn được giữ.")
    if re.fullmatch(r"(?:(?:cach|em muon|lam sao) )?(?:bo chon|huy chon|deselect)(?: tat ca)?(?: not)? "
                    r"(?:(?:trong|o|tren) )?piano ?roll(?: the nao| ra sao)?",words.strip(" !?.")):
        return SELECT
    if has("piano ?roll") and has(r"ctrl *\+? *a|control *\+? *a") and has("lo|nham|bo chon|huy chon|deselect"):
        return SELECT
    if has("phim dan|dan ngoai|ban phim midi|midi keyboard|controller") and has(
        "im|khong (?:keu|nghe|ra|phat|co)|mat tieng") and has("chuot|phim ao|click"):
        return INPUT
    if has("midi|not|dan") and not has("ket noi|xuat|export|midi out|edison|micro|vocal|import"):
        if has("luu|save") and has("project|du an|flp"):
            return SAVE
        if has("(?:vua|da) (?:choi|dan|danh|bam)|quen (?:bam |bat )?(?:record|ghi)|lay lai|score log") and has("quen|ghi|not|lay|luu"):
            return RECOVER
        if has("ghi|thu|luu|record") and has("not|midi") and has("bay gio|tu gio|sap|pattern|bat dau"):
            return CAPTURE
        if has("luu|ghi|thu") and has("midi") and has("not") and not has("file|tep|xuat"):
            return Guide("record","Xác định bước cần lưu nốt MIDI.",
                "Bạn muốn ghi từ bây giờ, lấy nốt đã chơi hay lưu project đang có nốt?",
                "Ghi mới và lấy nốt trong bộ đệm là hai việc khác nhau.", "Trước tiên kiểm tra đúng kênh và Pattern trong Piano roll.")
    if has("hi ?hats?|hat kin|hat dong") or has("hat") and has("clap") :
        if has("choi|gat|rat|harsh|sac qua") and (has("khong (?:muon )?(?:(?:use|dung|su dung|chinh|them) )?(?:eq|equalizer)|tranh eq|dung (?:use|dung) eq") or subject=="tone"):
            return TONE
        if has("nho|chim|yeu|be qua|qua be") and not has("velocity|luc danh|khong (?:use |dung )?gain"):
            return LEVEL
    if subject=="tone" and has("cach khac|lam tiep|thu gi|roi sao|con nua"):
        return TONE
    return None


def focused(q: Question,root: Path) -> Advice | None:
    if q.daw not in ("","FL Studio") or q.apply_preview or graph12.restricted(q.question,q.daw):
        return None
    words=normalized(q.question)
    from coach.clauses14 import cancelled
    if cancelled(q.question):
        a=clarify("Đã hủy yêu cầu vừa rồi.","Giữ nguyên bản đang làm.")
        a.conversation=q.conversation
        return a
    subject=q.conversation.subject if q.conversation else ""
    deny=bool(re.search(r"\b(?:khong (?:(?:muon|co|duoc|ho tro|cai) )?|chua (?:cai|co) |tranh |dung )(?:(?:use|dung|su dung|mo|them|can) )?(?:plugin )?(?:fruity )?limiter\b",words))
    related=bool(re.search(r"\b(?:bass|kick|side ?chain|ducking|plugin|may nen|compressor|808)\b",words)
                 or re.search(r"^(?:(?:the|vay|roi|gio|em|minh|con|lam|buoc|thu|cach|dung|use) )*(?:tiep|khac|sao|gi|nao|the nao)",words))
    if (deny and related or subject=="duck_alt" and related) and not re.search(r"\b(?:master|peak|chan dinh|bai moi)\b",words):
        a=clarify("Muốn bass nhường kick, chưa biết hai tiếng có che nhau không.",
            "Bạn đang có plugin nén nào hỗ trợ đầu vào sidechain ngoài?")
        a.explanation=("Nếu bass khó nghe khi kick vào, có thể hai tiếng che nhau. Hạ gain cố định làm bass nhỏ cả đoạn. "
                       "Với nén sidechain, kick điều khiển lúc máy nén hạ mức bass.")
        a.verify=("Trên bản sao, lặp cùng một ô. Nghe bass riêng rồi thêm kick, giữ nguyên mức bass. "
                  "So lúc kick vào với khoảng giữa hai cú. Nếu vẫn nghe rõ cả hai thì chưa cần nén. "
                  "Kiểm đầu vào sidechain của plugin trước khi thử.")
        a.limitations=["Chưa có bản thu để kết luận tiếng nào lấn tiếng nào. Chưa xác nhận máy nén phù hợp."]
        a.conversation=Conversation(subject="duck_alt")
        return a
    if plan:=q.pattern():
        if plan.question:
            a=clarify("Chưa xác định được vùng cần chuyển.",plan.question)
            a.conversation=q.conversation
            return a
        moving,held=plan.moving,plan.held
        return ground(Guide("pattern",f"Chuyển {moving}, giữ {held}",
            f"Trên bản sao, mở {plan.source}, giữ {held} tại đây. Kiểm tra {plan.destination} trước. "
            "Nếu đã có nốt, dừng và chọn một Pattern trống khác. F4 tìm ô trống kế tiếp, không đảm bảo đúng số. "
            f"Trở lại {plan.source}. Nếu chung kênh, trong Piano roll chỉ chọn hàng nốt {moving} sau khi nghe kiểm. "
            f"Nếu khác kênh, chỉ chọn nốt trên kênh {moving}. Tránh Split by channel vì nó tách mọi kênh có nốt. "
            f"Kiểm vùng sáng không có {held}. "
            "Khi đúng vùng mới Ctrl+X, mở Pattern đích đã xác nhận trống rồi Ctrl+V trên cùng kênh.",
            "Khi dán, căn lại theo ô và phách gốc vì vị trí có thể phụ thuộc phần đang hiển thị.",
            f"Căn hai Pattern cùng mốc trong Playlist. So vị trí, độ dài, velocity. Thử mute riêng {moving}, "
            f"{held} phải còn nguyên. Kiểm không phát trùng với clip gốc. Nếu sai, quay lại bản gốc."),q,root)
    from .drums15 import coach_drums
    if answer:=coach_drums(q,root):
        return answer
    if (re.search(r"\b(?:ban tong|stereo mix|ban mix tong)\b",words)
            and re.search(r"\b(?:be|vocal|giong hat|giong chinh)\b",words)
            and re.search(r"\b(?:phu am|mat chu|mat loi|nuot chu|che loi|che giong)\b",words)):
        # This is listening guidance, never an allegation about an unheard mix.
        from .coaching import source
        try:
            version,rows=kb.lookup(("pop-bvs",),root)
            row,=rows
            if version!=kb.active(root) or row["id"]!="pop-bvs" or not graph12.safe_note(row):
                raise ValueError("source")
            ref=source(row)
        except (ValueError,KeyError,OSError,TypeError,sqlite3.Error):
            return clarify("Chưa kiểm tra được nguồn về bè hát.","Bạn có bản giọng riêng để so với bản tổng không?")
        return Advice(scope="knowledge",summary="Kiểm một chữ trên bản tổng",
            next_action="Trong Playlist, lặp hai ô quanh chữ dễ mất. Ghi mốc phụ âm cuối rồi nghe lại cả câu ở cùng mức.",
            explanation="Một phụ âm mờ có thể do cách nhả chữ hoặc do nhiều tiếng cùng lúc. Chỉ ghi điều nghe được.",
            verify="Nếu có project hoặc stem, thử tắt riêng một bè trên bản sao. Đảo thứ tự A/B sau cân mức và so đúng chữ đó. Nếu chỉ có bản tổng, đối chiếu chữ lặp ở câu khác và để ngỏ nguyên nhân.",
            limitations=["Chưa nghe tệp. Bản tổng không xác định được kênh nào che giọng."],
            sources=[ref],index_version=version,topic=kb.reference("pop-bvs",ref.section))
    guide=choose(words,subject)
    if not guide:
        return None
    return ground(guide,q,root)


def ground(guide: Guide,q: Question,root: Path) -> Advice:
    from .coaching import source
    try:
        chapter="fl-"+guide.chapter
        version,rows=rows_for([chapter],root)
        if version!=kb.active(root) or chapter in kb.revoked(root):
            raise ValueError("source changed")
        ref=source(rows[0])
    except (ValueError,KeyError,OSError,TypeError,sqlite3.Error):
        return clarify("Chưa xác minh được tài liệu đang dùng.","Bạn có thể kiểm lại mục Help của cửa sổ đang mở không?")
    return Advice(scope="knowledge",summary=guide.summary,next_action=guide.step,
        explanation=guide.why,verify=guide.check,sources=[ref],index_version=version,
        topic=kb.reference(chapter,ref.section),conversation=Conversation(subject=guide.subject,
            composition=q.conversation.composition if q.conversation else None),
        limitations=["Chưa kiểm tra project hoặc phiên bản cài đặt. Đối chiếu Help trong FL Studio trên Windows."])
