"""FL actions with positive evidence; a window name alone is not an instruction."""
import re
from .intent import fold
from .clauses14 import movement, normalized, parse

GHOST = r"ghost channels?|ghost notes?(?= (?:trong|o|tai) piano roll)|piano roll.*ghost notes?|not mo|(?:not|notes?) (?:cua |tu )?(?:kenh|channel) (?:khac|kia)"
DENIAL = re.compile(r"\b(?:khong|chua|khoan|tranh|dung (?:dung|doi|chinh)) "
                    r"(?:(?:muon|can|dung|dung den|chinh|doi|thu|them|hoi|su dung|lam|ban ve) )*"
                    r"(side ?chain|ducking|swing|eq|velocity|luc (?:danh|go|nhan|(?:tung |moi )?(?:not|nhat))|quantize|gain|nen|tempo|voicing)\b")
PROHIBITED = {"sidechain":"duck","ducking":"duck","swing":"swing","velocity":"force",
              "quantize":"quant","eq":"eq","gain":"gain","nen":"comp","voicing":"voices"}


def blocked(text: str) -> tuple[str,set[str]]:
    keys={"force" if m[1].startswith("luc ") else PROHIBITED.get(m[1].replace(" ",""),m[1]) for m in DENIAL.finditer(text)}
    return DENIAL.sub(" ",text),keys


def operations(text: str) -> tuple[str,...]:
    intent=parse(text)
    text,denied=blocked(normalized(re.sub(r"\bthử\b","try",text,flags=re.I)).replace("use ","dung ").replace("-"," "))
    def has(pattern: str) -> bool:
        return bool(re.search(r"\b(?:"+pattern+r")\b",text))
    names=[]
    if has("not|notes?|piano roll") and has("rut ngan|ngan lai|do dai not|keo dai|cat ngan|note length|duoi not") and not has("quantizer|quantize|gate"):
        names.append("length")
    if has("pattern") and has("tao|them|tao moi|mau trong|pattern (?:moi|trong)|empty|f4") and not has("playlist|clip|copy|clone|nhan doi|ghi|thu am"):
        names.append("empty")
    if has("limiter|gioi han dinh") and has("peak|dinh|tran|ceil|master|limit") and not has("side ?chain|duck|comp"):
        names.append("limit")
    if has("velocity|luc danh|luc go|luc nhan|(?:doi|chinh|tang|giam) luc (?:(?:tung|moi) )?(?:not|nhat|hi ?hats?|snare|kick|trong)") and has("hi ?hats?|not|notes?|chinh|doi|dan|tang|giam|ha|nang") and not has("fpc|pad|scale levels"):
        names.append("force")
    if has("mo|vao|hien|bat|goi") and has("piano roll") and not has(GHOST) and not has("dau not|luoi|onset|vi tri|timing|quantize|nhap|import") and not names:
        names.append("grid")
    if has("mute|tat tieng|tat tam") and has("kenh|channel") and not has("insert|mixer|clip|playlist"):
        names.append("mute")
    if has("midi") and has("khong keu|im|khong co tieng|khong (?:phat|ra|nghe|len)(?: duoc)? (?:am thanh|tieng)") and not has("file|tep|midi out"):
        names.append("input")
    if has("thu (?:am |lai )?(?:giong|hat|vocal|mic|micro|loi)|ghi am|record") and has("giong|hat|vocal|mic|micro") and not has("ban thu|edison|midi|sau khi thu"):
        names.append("recording")
    if has(r"reverb|reeverb|vang(?! len\b)|pre ?delay") and has("vocal|giong|loi hat|r&b") and not has("l.cut|sep|width|thap|am tram|giam u|duc|low cut"):
        names.append("space")
    if has("lufs") and has("la gi|giai thich|nghia|hieu|khai niem") and not has("fabfilter|pro l|true peak"):
        names.append("lufs")
    if has("eq|eq2|equalizer") and has("choi|gat|harsh|hi ?hats?|sang qua"):
        names.append("eq")
        if has("compressor|compression|may nen"):
            names.append("comp")
    if "duck" in denied and has("kick|cu da") and has("bass|808|sub"):
        names.append("low")
    for field in ("length","force"):
        edits=[i for i in intent if i.field==field]
        if edits and not any(i.operation=="edit" for i in edits):
            denied.add(field)
    return tuple(name for name in names if name not in denied)


def action(name: str, words: str, note: str) -> str:
    moves=[x for x in parse(words) if x.field==name and x.operation=="edit"] if name in ("force","length") else []
    if len(moves)>1:
        if any(x.direction*y.direction<0 and x.target==y.target for x in moves for y in moves):
            return "Cùng một đối tượng có hai hướng trái nhau. Bạn muốn tăng hay giảm?"
        return " ".join(action(name,x.raw,note) for x in moves) if all(x.raw!=words for x in moves) else "Bạn muốn chỉnh hướng nào cho từng kênh?"
    clause=moves[0] if moves else None
    if name=="length":
        direction="phải" if clause and clause.direction>0 else "trái" if clause and clause.direction<0 else "vị trí mong muốn"
        return f"Trong Piano roll, chọn Draw rồi kéo mép phải của nốt sang {direction}. Giữ nguyên đầu nốt và kiểm tra Snap."
    if name=="force":
        target=("hi-hat" if clause.target in ("hat","hi hat") else clause.target) if clause and clause.target!="notes" else "nhạc cụ"
        if clause and clause.direction:
            level="cao" if clause.direction>0 else "thấp"
            order=level+(" dần theo thứ tự nốt" if clause.scope=="ramp" else " hơn cùng một lượng ở những nốt đã chọn")
        else:
            order="đến mức muốn thử"
        return f"Trong Channel Rack, chọn kênh {target}, mở Graph Editor → Velocity (lực đánh). Kéo các cột lực {order}. Trong Piano roll, dùng hàng Velocity dưới lưới."
    return {
        "empty":"Chọn Patterns → Find next empty (F4). Đặt tên cho Pattern trống vừa chọn rồi viết nhịp trong Channel Rack.",
        "limit":"Trên Master, mở Fruity Limiter → LIMIT. Kiểm tra CEIL rồi hạ trần từng ít một trên bản sao.",
        "grid":"Trong Channel Rack, chọn kênh nhạc cụ rồi nhấn F7 để mở Piano roll.",
        "eq":"Mở Fruity Parametric EQ 2 trên Insert của nhạc cụ. Thử hạ nhẹ một vùng gây chói rồi bật tắt EQ ở cùng mức nghe.",
        "low":"Giữ nguyên mức kick, hạ nhẹ bass trong Mixer trên bản sao.",
    }.get(name,note)
