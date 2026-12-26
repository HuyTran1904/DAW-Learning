from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("fl_mix")


@pytest.mark.parametrize(("sid", "questions"), [
    ("fl-polarity", ["Hai lớp kick mỏng đi thì thử đảo cực ở đâu?", "Đảo cực tính trên Mixer làm gì"]),
    ("fl-swap", ["Muốn đổi hai kênh loa trái phải", "Cách đảo trái phải của bản thu stereo trên FL"]),
    ("fl-pan", ["Khi pan hết trái chuyện gì xảy ra với bên phải", "Panning trong Mixer của FL hoạt động thế nào"]),
    ("fl-pre-fx", ["Fader sau hiệu ứng hay nằm trước plugin?", "Muốn giảm đầu vào máy nén chứ không phải đầu ra"]),
    ("fl-solo-state", ["Bỏ solo làm kênh đang mute kêu lại", "Giữ trạng thái mute khi thoát solo ở đâu"]),
    ("fl-pdc", ["Làm sao bật bù trễ tự động trên Mixer", "Plugin delay compensation dùng khi nào"]),
    ("fl-pdc-auto", ["Automation bị trễ khi thêm plugin", "Bật Compensate automations để làm gì"]),
    ("fl-duck", ["Sidechain kick và bass bằng Fruity Limiter như thế nào", "Làm sao cho bass né kick?"]),
    ("fl-knee", ["Knee mềm khác knee cứng trong Fruity Limiter thế nào", "Chỉnh COMP Knee ở đâu"]),
    ("fl-solo-band", ["Làm sao solo một band trong Fruity Parametric EQ 2", "Dùng nút tai nghe để nghe riêng dải EQ"]),
    ("fl-eq-slope", ["Chọn Filter Slope trong Fruity Parametric EQ 2", "So Gentle và Steep quanh tần số cắt"]),
    ("fl-eq-width", ["Thu hẹp band trong Fruity Parametric EQ 2", "Chỉnh BW trong EQ 2 ra sao?"]),
    ("fl-room-low", ["Đuôi vang bị đục khi thêm kick", "Cách lọc trầm tiếng vang bằng Fruity Reeverb 2"]),
    ("fl-room-delay", ["Chỉnh khoảng trễ tiếng vang bằng Reeverb 2", "Predelay reverb có làm đổi thời gian vang không"]),
    ("fl-room-width", ["Thay đổi độ rộng phần vang bằng SEP", "Cách thu hẹp tiếng vang trong Fruity Reeverb 2"]),
    ("fl-ping", ["Delay qua lại hai bên trong Fruity Delay 3", "Làm sao tạo tiếng vọng đổi bên với nguồn mono"]),
    ("fl-echo-filter", ["Dùng filter trong feedback của Delay 3 như thế nào", "Làm sao cho tiếng lặp tối dần"]),
])
def test_mix_actions(library: Path, sid: str, questions: list[str]) -> None:
    chapter = next(r for r in kb.catalog() if r["id"] == sid)
    for text in [*questions, chapter["exercise"]["question"], chapter["objective"]]:
        result = coach(Question(question=text, daw="FL Studio"), root=library)
        assert result.sources and result.sources[0].id == sid + ":" + chapter["section"], text
        assert result.practice and result.explanation and result.verify and result.limitations
        assert not result.observations and not result.clips


@pytest.mark.parametrize(("editor", "question", "expected"), [
    ("FL Studio", "Fruity Parametric EQ 2 BW", "fl-eq-width"),
    ("FL Studio", "Fruity Parametric EQ 2 solo", "fl-solo-band"),
    ("FL Studio", "Fruity Parametric EQ 2 slope", "fl-eq-slope"),
    ("FL Studio", "Fruity Parametric EQ 2", "fl-peq2"),
    ("FL Studio", "Fruity Reeverb 2", "fl-verb2"),
    ("FL Studio", "Fruity Reeverb 2 predelay", "fl-room-delay"),
    ("FL Studio", "Fruity Reeverb 2 SEP", "fl-room-width"),
    ("FL Studio", "Fruity Reeverb 2 L.CUT", "fl-room-low"),
    ("FL Studio", "Fruity Limiter knee", "fl-knee"),
    ("FL Studio", "Sidechain trong Fruity Limiter", "fl-duck"),
    ("FL Studio", "Fruity Delay 3 Feedback Cutoff", "fl-echo-filter"),
    ("FL Studio", "Fruity Delay 3 Ping Pong", "fl-ping"),
    ("FL Studio", "Fruity Delay 3", "fl-delay3"),
    ("FL Studio", "Lọc trầm ở side chain của Pro C3 trong FL Studio", "ff-c-sidechain"),
    ("Ableton Live", "Fruity Limiter sidechain trong FL", "fl-duck"),
])
def test_mix_control_beats_plugin_overview(library: Path, editor: str, question: str, expected: str) -> None:
    result = coach(Question(question=question, daw=editor), root=library)
    assert result.sources and result.sources[0].id.startswith(expected + ":")


def test_revoked_control_cannot_be_replaced_by_overview(tmp_path: Path) -> None:
    request = Question(question="Fruity Parametric EQ 2 BW", daw="FL Studio")
    assert coach(request, root=tmp_path).topic == "ref-fl-eq-width"
    kb.remove("fl-eq-width", tmp_path)
    kb.rollback(tmp_path)
    result = coach(request, root=tmp_path)
    assert not result.sources and result.scope == "missing"


@pytest.mark.parametrize(("expected", "question"), [
    ("fl-ping", "Muốn tiếng delay chạy qua chạy lại từ tai trái sang tai phải"),
    ("fl-ping", "Chỉnh echo sang 2 bên thế nào?"),
    ("fl-echo-filter", "Muốn tiếng delay tối dần mỗi lần lặp"),
    ("fl-duck", "Làm cách nào để bass nhỏ xuống mỗi khi kick đánh trong FL Studio?"),
    ("fl-duck", "Tại sao bass đè lên kick, muốn dùng side chain FL"),
    ("fl-solo-band", "Làm sao để nghe riêng một dải trong EQ của FL?"),
    ("fl-eq-width", "Tăng giảm độ rộng của một band EQ"),
    ("fl-eq-slope", "Cắt dốc hơn trong EQ của FL Studio"),
    ("fl-room-low", "Mình cần cắt bớt bass trong đuôi reverb"),
    ("fl-room-delay", "Đặt pre delay cho reverb FL ở đâu"),
    ("fl-swap", "Đổi bên trái với bên phải của file stereo trong FL"),
    ("fl-polarity", "Đảo pha 180 độ ở Mixer FL"),
    ("fl-room-width", "Mở rộng tiếng reverb ra hai bên"),
    ("fl-mute-clip", "Muốn tắt một đoạn trống trên Playlist mà không tắt các đoạn khác"),
    ("fl-stretch-clip", "Kéo giãn sample vừa 4 bar trong Playlist"),
    ("fl-split-layers", "Có cách nào tách Pattern ra thành từng nhạc cụ không"),
    ("fl-loop-return", "Loop bỏ phần mở đầu trên Playlist"),
    ("fl-crossfade", "Nối 2 file audio không bị click trong FL"),
])
def test_described_result_without_plugin_name(library: Path, expected: str, question: str) -> None:
    answer = coach(Question(question=question, daw="FL Studio"), root=library)
    assert answer.topic == f"ref-{expected}"
    assert answer.sources[0].id.startswith(expected + ":")


@pytest.mark.parametrize(("expected", "question"), [
    ("fl-eq-slope", "Không muốn chỉnh độ rộng, muốn chỉnh độ dốc trong Fruity Parametric EQ 2"),
    ("fl-eq-width", "Không cần solo band, chỉ muốn chỉnh BW trong PEQ2"),
    ("fl-room-low", "Mình muốn lọc bớt bass trong reverb, không cần mở rộng tiếng reverb"),
    ("fl-echo-filter", "Không cần delay qua lại, mình cần tiếng delay tối dần"),
    ("fl-swap", "Không cần đảo pha mà muốn đổi bên trái với bên phải trong Mixer"),
    ("fl-knee", "Tôi không muốn dùng sidechain mà cần chỉnh knee trong Fruity Limiter"),
    ("fl-eq-width", "Trong PEQ2 khong can slope ma muon chinh BW"),
    ("fl-ping", "Muốn delay qua lại hai bên, không cần tiếng delay tối dần"),
])
def test_conflicting_controls_prefer_requested_operation(library: Path, expected: str, question: str) -> None:
    answer = coach(Question(question=question, daw="FL Studio"), root=library)
    assert answer.topic == f"ref-{expected}"


def test_additive_request_preserves_both_controls(library: Path) -> None:
    _, rows = kb.search("Không chỉ muốn chỉnh BW mà còn chỉnh slope trong PEQ2", library, daw="FL Studio")
    assert {r["id"] for r in rows} >= {"fl-eq-width", "fl-eq-slope"}
