from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("fl_write")


@pytest.mark.parametrize(("sid", "prompts"), [
    ("fl-write-seed-turn", ["Lặp mô típ sao cho vẫn quen mà bớt nhàm?", "Biến tấu giai điệu chỉ đổi đuôi câu"]),
    ("fl-write-word-image", ["Lời bài hát chung chung quá, thêm chi tiết gì?", "Đưa hình ảnh vào lời bài hát"]),
    ("fl-write-word-rhyme", ["So cách gieo vần AABB với ABAB", "Gieo vần chéo trong lời nhạc là gì?"]),
    ("fl-write-song-bank", ["Chỉ có tiêu đề thì bắt đầu sáng tác sao", "Lưu ý tưởng bài hát mới thế nào"]),
    ("fl-write-song-cut", ["Bỏ bớt lời thừa trong bài bằng cách nào", "Sửa bản nháp bài hát ở đâu trước"]),
    ("fl-write-verse-gap", ["Nhạc đệm chen lời trong verse", "Muốn chừa khoảng cho giọng trong verse"]),
    ("fl-write-word-shape", ["Giai điệu đi theo nghĩa của từ gọi là gì", "Word painting làm thế nào trong FL"]),
    ("fl-write-one-pitch", ["Hook một nốt làm sao cho hay", "Viết melody chỉ dùng một nốt"]),
    ("fl-write-hook-line", ["Viết chorus sao cho dễ nhớ", "Điệp khúc khó nhớ thì thử gì"]),
    ("fl-write-note-span", ["Giai điệu đều đều có nên đổi độ dài nốt", "Nốt dài ngắn xen kẽ trong melody"]),
    ("fl-write-bridge-view", ["Viết lời bridge sao cho không lặp lại verse", "Bridge nên kể gì"]),
    ("fl-write-answer-voice", ["Cách viết bè theo hợp âm đệm", "Chọn nốt trụ cho bè hát"]),
    ("fl-write-five-tones", ["Muốn dùng ngũ cung trưởng để viết melody", "Cách viết giai điệu năm nốt"]),
    ("fl-write-one-loop", ["Viết cả bài từ một loop", "Chỉ có một vòng lặp thì viết đoạn hát thế nào"]),
    ("fl-write-hum-first", ["Tìm melody bằng cách ngân trước hợp âm", "Không có đàn thì nghĩ giai điệu thế nào"]),
    ("fl-write-tone-first", ["Bắt đầu sáng tác từ âm sắc", "Lấy một tiếng gõ làm ý nhạc"]),
    ("fl-write-time-box", ["Hay bỏ dở bài vì ngồi sửa mãi", "Cách phác bài nhanh trong mười phút"]),
])
def test_write_creative_option_and_source(library: Path, sid: str, prompts: list[str]) -> None:
    row = next(r for r in kb.catalog() if r["id"] == sid)
    assert row["evidence"] == "creative-option" and row["publisher"] == "Splice"
    assert not row["rights"]["embed"] and not row["rights"]["training"]
    for text in [*prompts, row["exercise"]["question"], row["objective"]]:
        answer = coach(Question(question=text, daw="FL Studio"), root=library)
        assert answer.topic == "ref-" + sid, (text, answer.topic)
        assert answer.sources[0].id == sid + ":" + row["section"]
        assert answer.sources[0].url.startswith(row["url"] + "#:~:text=")
        assert answer.limitations and answer.practice and answer.verify
        assert not answer.observations and not answer.clips


def test_rhyme_phrase_keeps_real_problem_ambiguous() -> None:
    from coach.intent import parse

    assert not parse("Gieo vần để câu nhạc dễ nhớ").clarify
    assert parse("Bài này có vấn đề gì?").clarify
    assert parse("Gieo vần để hát nhưng bản thu có vấn đề gì?").clarify


def test_melody_variants_only_change_the_intended_steps() -> None:
    import numpy as np
    from coach.mix_examples import render

    a, b = render("fl-write-seed-turn")
    np.testing.assert_array_equal(a[:7*len(a)//8], b[:7*len(a)//8])
    assert np.std((a-b)[7*len(a)//8:]) > .04
    a, b = render("fl-write-note-span")
    assert b.reshape(8, -1).any(axis=1).tolist() == [True, True, True, False, True, True, True, False]
    assert a.reshape(8, -1).any(axis=1).all()
    a, b = render("fl-write-one-pitch")
    assert np.flatnonzero(a.reshape(8, -1).any(axis=1)).tolist() == [0, 2, 4, 6]
    assert np.flatnonzero(b.reshape(8, -1).any(axis=1)).tolist() == [0, 1, 4, 5]
