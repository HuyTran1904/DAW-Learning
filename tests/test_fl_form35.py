from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("fl_form")


@pytest.mark.parametrize(("sid", "questions"), [
    ("fl-arrange-clone", ["Muốn thử hai bố cục trong một file FLP", "Làm sao đổi thứ tự các đoạn mà vẫn giữ bản cũ?"]),
    ("fl-split-layers", ["Tách từng kênh ra khỏi Pattern trên FL Studio", "Chia Pattern theo nhạc cụ để phối phần mở đầu"]),
    ("fl-mute-clip", ["Tắt một clip trống thôi chứ không tắt cả hàng", "Muốn mute từng clip ở Playlist"]),
    ("fl-loop-return", ["Làm sao bỏ qua intro khi lặp lại bài?", "Đặt Song Loop ở đâu"]),
    ("fl-slice-fill", ["Cắt cùng lúc ba lớp trống trên Playlist", "Làm sao cắt nhiều clip đúng một vạch?"]),
    ("fl-stretch-clip", ["Kéo dài Audio Clip cho khớp hai ô nhịp", "Cách co giãn clip trên Playlist"]),
    ("fl-crossfade", ["Làm sao nối hai clip mà không bị khựng trong FL?", "Tạo crossfade hai clip trong Playlist"]),
    ("fl-hold", ["Cho automation nhảy bậc ở đầu hook", "Đổi đường automation sang Hold ở đâu?"]),
])
def test_form_actions(library: Path, sid: str, questions: list[str]) -> None:
    chapter = next(r for r in kb.catalog() if r["id"] == sid)
    for text in [*questions, chapter["exercise"]["question"], chapter["objective"]]:
        result = coach(Question(question=text, daw="FL Studio"), root=library)
        assert result.sources and result.sources[0].id == sid + ":" + chapter["section"], text
        assert result.practice and result.explanation and result.verify and result.limitations
        assert not result.observations and not result.clips


@pytest.mark.parametrize(("prompt", "sid"), [
    ("Xuất WAV từng kênh Mixer ra file riêng", "fl-export"),
    ("Tạo Pattern mới", "fl-pattern"),
    ("Cách tạo Automation Clip", "fl-automation"),
    ("Phát ở chế độ PAT hay SONG", "fl-transport"),
])
def test_arrangement_does_not_swallow_other_actions(library: Path, prompt: str, sid: str) -> None:
    result = coach(Question(question=prompt, daw="FL Studio"), root=library)
    assert result.sources[0].id.startswith(sid + ":")
