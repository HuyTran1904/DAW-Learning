from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("fl_rhythm")


@pytest.mark.parametrize(("sid", "prompts"), [
    ("fl-step-roll", ["Làm sao tạo hi hat roll trong một step?", "Cho một bước trống kêu nhiều lần"]),
    ("fl-step-shift", ["Cách đẩy trễ một bước trong Graph Editor", "Chỉ muốn một cú snare trễ hơn một chút"]),
    ("fl-swing-trim", ["Thêm swing làm hai nốt dính nhau", "Truncate swing notes để làm gì"]),
    ("fl-step-burn", ["Muốn sửa riêng lần lặp cuối trên Channel Rack", "Chuyển bước mờ thành bước thật trong Pattern"]),
    ("fl-track-shift", ["Dời cả hàng trống trễ đi một chút", "Làm sao cho cả kênh clap vào muộn hơn"]),
    ("fl-gate-time", ["Giới hạn độ dài nốt trong cả kênh", "Cách rút nốt dài mà không đổi nốt ngắn"]),
    ("fl-hat-choke", ["Làm sao để closed hat ngắt open hat?", "Hai kênh hi hat dùng Cut by thế nào"]),
    ("fl-arp-rate", ["Muốn rải hợp âm nhanh hơn mà giữ nguyên tempo", "Tốc độ rải trong Channel Settings"]),
    ("fl-quant-zone", ["Quantize chỉ những nốt gần lưới", "Chỉnh Sensitivity trong Piano roll Quantizer"]),
    ("fl-quant-tail", ["Giữ độ dài khi quantize trong Piano roll", "Leave end time với Leave duration khác gì nhau"]),
    ("fl-pad-dynamics", ["Đổi mẫu theo velocity trên FPC", "Làm sao cho gõ mạnh và nhẹ trên cùng pad ra hai tiếng"]),
    ("fl-pad-cycle", ["Round robin trên pad FPC làm sao dùng?", "Muốn luân phiên mẫu trống khi gõ cùng lực"]),
    ("fl-audio-downbeat", ["Chọn phách đầu trong NewTime", "Căn phách một cho loop có lấy đà"]),
    ("fl-audio-warp", ["Sửa một cú gõ bị muộn trong NewTime", "Kéo riêng một cú trong bản thu mà không dời cả loop"]),
    ("fl-audio-groove", ["Áp groove vào audio bằng NewTime", "Dùng Groove Knob trên loop như thế nào"]),
    ("fl-audio-shift", ["Dời nhiều marker cùng lúc trong NewTime", "Muốn dịch nhóm marker trong loop"]),
])
def test_rhythm_lesson_by_ear_or_named_control(library: Path, sid: str, prompts: list[str]) -> None:
    row = next(r for r in kb.catalog() if r["id"] == sid)
    for text in [*prompts, row["exercise"]["question"], row["objective"]]:
        answer = coach(Question(question=text, daw="FL Studio"), root=library)
        assert answer.topic == "ref-" + sid, (text, answer.topic)
        assert answer.sources[0].id == sid + ":" + row["section"]
        assert answer.sources[0].url.startswith(row["url"] + "#:~:text=")
        assert answer.limitations and answer.practice and answer.verify
        assert not answer.observations and not answer.clips


def test_quantizer_revocation_does_not_fall_back_to_start_time(tmp_path: Path) -> None:
    q = Question(question="Quantizer Sensitivity", daw="FL Studio")
    assert coach(q, root=tmp_path).topic == "ref-fl-quant-zone"
    kb.remove("fl-quant-zone", tmp_path)
    kb.rollback(tmp_path)
    answer = coach(q, root=tmp_path)
    assert not answer.sources and answer.scope == "missing"
