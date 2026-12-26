"""Open development prompts, independent of the sealed retrieval set."""
import json
from pathlib import Path

import pytest

from api.coaching import Question, coach, needs_audio
from coach import knowledge as kb

ORIGINAL=json.loads(Path(__file__).with_name("requests351.json").read_text("utf8"))
# Two paraphrases, a contrast, required text and an incompatible action.
CASES=[
    ("Lam RnB 4 o Re thu", "Em cần vòng R&B 4 bars D minor", "Đếm 3/4 như nào?", ["rê thứ","4 ô","dm","r&b"], "đọc số chỉ nhịp"),
    ("Neo-soul 8 bars hợp âm", "viet vong hop am neo soul tam o", "Đặt số chỉ nhịp 6/8 trong FL", ["8 ô","neo","giọng"], "đếm"),
    ("Viet vong RnB Cm","R&B, cho em vài hợp âm ở Đô thứ","Mượn hợp âm thứ trong đoạn trưởng ra sao?",["đô thứ","cm","về"],"trong đoạn trưởng"),
    ("Trial FL không xuất được", "Em dùng bản thử, export bị lỗi", "Xuất WAV riêng từng Insert", ["định dạng","thông báo","midi"],"bật split"),
    ("FL xuat wav khong thay file", "Render WAV xong không có tệp", "Xuất WAV trong FL Studio", ["thư mục","wav","vùng"],"bật split"),
    ("lo bam ctrl+a bo sao", "Muốn hủy chọn hết sau ctrl a", "Ctrl A trong Piano roll bỏ chọn sao", ["piano roll","playlist"],"rút"),
    ("Hủy chọn hết nốt Piano roll","Piano roll bỏ chọn Ctrl+A bằng gì","Tăng độ dài nốt Piano roll",["bỏ chọn","ctrl+d"],"rút"),
    ("chon vung piano roll", "Tô đen một đoạn Piano roll", "Đổi độ dài trong piano roll", ["nốt","thời gian","thước"],"rút"),
    ("thu dai qua cat bot phan du", "Cắt ngắn đoạn thừa sau khi ghi", "Đổi độ dài nốt trong piano roll", ["midi","playlist","âm thanh"],"đã đo"),
    ("808 đè kick, làm sao hết?", "kick va 808 bi lan nhau", "Kick và 808 đánh chung nhịp thế nào?", ["đuôi","solo","phổ","stem"],"đã đo"),
    ("làm nhạc Pop RnB từ con số 0","Bắt đầu bài R&B từ đầu tới cuối","Đếm 3/4 như nào?",["dự án","hợp âm","xuất"],"3/4"),
    ("lam day vocal rnb","Giọng hát mỏng, làm sao dày hơn", "Cách dùng reverb cho vocal", ["thu đúp","mức","lời"],"reverb"),
]


@pytest.fixture(scope="module")
def root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder=tmp_path_factory.mktemp("kb")
    kb.build(folder)
    return folder


@pytest.mark.parametrize("i", range(12))
@pytest.mark.parametrize("variant",range(4))
def test_task(i: int, variant: int, root: Path) -> None:
    second,third,other,terms,wrong=CASES[i]
    prompt=[ORIGINAL[i],second,third,other][variant]
    q=Question(question=prompt,daw="FL Studio",genre="R&B" if variant in (1,2) else "",
               previous="ref-fl-pattern" if variant==2 else "")
    a=coach(q,root=root)
    text=" ".join([a.summary,a.explanation,a.next_action,a.verify]).lower()
    assert a.next_action and not a.observations and not needs_audio(q)
    if variant==3:
        assert not all(s in text for s in terms),text
        assert a.scope!="missing" and a.sources
    else:
        assert all(s in text for s in terms) and wrong not in text,text
        assert len(a.choices)<=3
        if i in (3,5,8):
            assert a.scope=="missing" and a.choices
        else:
            assert a.scope=="knowledge" and a.verify
        if i==6:
            assert "bỏ chọn" in a.summary.lower() and "bỏ chọn" in a.next_action.lower()


@pytest.mark.parametrize("length", ["4 ô nhịp","4 bars","8 o nhip","16 ô"])
def test_duration_not_meter(length: str,root: Path) -> None:
    hits=kb.search("Hướng dẫn viết vòng hợp âm R&B "+length,root,daw="FL Studio")[1]
    assert hits[0]["id"]=="mt-bestsellerprogression"

@pytest.mark.parametrize("text,expected", [
    ("4 ô nhịp",4), ("ô nhịp thứ 4",None), ("4/4",None), ("ở giây thứ 4",None), ("4 hợp âm",None),
])
def test_length_not_location(text: str, expected: int | None) -> None:
    from coach.studio_task import bar_count
    assert bar_count(text)==expected


def test_removed_and_clarifications(root: Path,tmp_path: Path) -> None:
    for i in (3,5,8):
        reply=coach(Question(question=ORIGINAL[i],daw="FL Studio"),root=root)
        for choice in reply.choices:
            next_answer=coach(Question(question=choice,daw="FL Studio",previous=reply.topic),root=root)
            assert next_answer.scope=="knowledge" and next_answer.sources, (choice,next_answer.summary)
    kb.build(tmp_path)
    kb.remove("mt-bestsellerprogression",tmp_path)
    reply=coach(Question(question=ORIGINAL[0],daw="FL Studio"),root=tmp_path)
    assert not reply.sources and reply.scope=="missing"
