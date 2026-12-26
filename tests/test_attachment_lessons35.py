"""A selected audio file alone is not a request to measure it."""
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach, needs_audio
from coach.intent import fold
from test_mix_coach import wav


@pytest.fixture(scope="module")
def index(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("attachment_lessons")


@pytest.mark.parametrize("text,source", [
    ("Đẩy tín hiệu lên mà chặn đỉnh trong Fruity Limiter ở trang nào?", "fl-limiter"),
    ("Trong FL xem clip dùng kênh nào bằng Project Picker", "fl-project-picker"),
    ("Làm sao cho âm lượng tự to dần trước đoạn điệp khúc?", "fl-automation"),
    ("Trong Audacity tiếng xì trắng hay hồng có nhiều năng lượng ở phần trầm hơn?", "aud-noise-colour"),
    ("Để đo độ lớn cả chương trình và đỉnh giữa các mẫu theo chuẩn phát sóng thì đọc tài liệu nào?", "itu-1770"),
    ("Trong librosa tại sao đổi độ dài khung lại làm thay đổi đường biểu diễn độ lớn RMS?", "mir-rms"),
    ("Em giữ một nốt trầm suốt mấy lần đổi hợp âm phía trên để làm gì?", "mt-pedalpoint"),
    ("Bass là nốt thứ ba trong hợp âm ba thì là đảo mấy?", "mt-invertedtriads"),
    ("Cách tính khoảng cách tối thiểu giữa hai peak với scipy", "peak-find"),
    ("Trong trap nên viết đường 808 bám sát trống cái hết không?", "trap-splice"),
    ("Trong FL nghe thử toàn bộ bản phối như phát qua một loa để kiểm tra tương thích bằng cách nào?", "fl-fold"),
])
def test_do_not_send_current_wav_for_a_lesson(text: str, source: str, index: Path) -> None:
    for question in (text, fold(text)):
        q = Question(question=question, previous="mono", marker=[3., 4.])
        assert not needs_audio(q)
        # Check a direct API client that still includes unrelated bytes.
        answer = coach(q, wav(), root=index)
        assert answer.scope == "knowledge" and not answer.observations
        assert answer.sources and answer.sources[0].id.startswith(source + ":")
        assert not answer.listen_window


@pytest.mark.parametrize("text,skill", [
    ("Đo RMS từ 1 đến 2 giây như trong librosa", "level"),
    ("Trong FL, kiểm tra mono file này", "mono"),
    ("Đo đỉnh bản mix của em sau khi dùng Fruity Limiter", "peak"),
    ("Nghe bass ở giây 3", "bass"),
    ("Kiểm tra độ lớn", "level"),
    ("Đo true peak", "peak"),
    ("Mono", "mono"),
])
def test_explicit_checks_keep_the_selected_file(text: str, skill: str, index: Path) -> None:
    q = Question(question=text)
    assert needs_audio(q)
    result = coach(q, wav(), root=index)
    assert result.scope == skill and result.observations and result.verify and result.limitations
