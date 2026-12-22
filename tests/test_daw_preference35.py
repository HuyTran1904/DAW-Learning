from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from pydantic import ValidationError
from api.coaching import Question, coach
from api.study_catalog import study_cards
from coach import knowledge as kb


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("workstations")


@pytest.mark.parametrize(("question", "expected"), [
    ("Cắt một nốt dài thành nhiều nốt ngắn", "fl-chopper"),
    ("Muốn kéo nốt cho liền tiếng đến nốt tiếp theo", "fl-articulate"),
    ("Chèn một tiếng gõ nhẹ ngay trước snare", "fl-flam"),
    ("Rải hợp âm qua hai quãng tám", "fl-arp"),
    ("Quạt dây hợp âm giống guitar", "fl-strum"),
    ("Vẽ đường cho núm cutoff tự mở dần", "fl-automation"),
    ("Trong Live 12 chèn một tiếng gõ nhẹ ngay trước snare", "live-midi-ornament"),
    ("Muốn kéo nốt cho liền tiếng đến nốt tiếp theo trong Ableton", "live-midi-span"),
    ("Ngũ cung", "lm-pentatonic"),
    ("Chuyển nốt dưới lên trên một quãng tám thì tên quãng thay đổi thế nào?", "mt-inversionofintervals"),
])
def test_fl_studio_context(library: Path, question: str, expected: str) -> None:
    result = coach(Question(question=question, daw="FL Studio"), root=library)
    assert result.sources and result.sources[0].id.split(":")[0] == expected
    assert result.practice and result.verify


def test_explicit_selection_and_followup_keep_source(library: Path) -> None:
    question = "Muốn kéo nốt cho liền tiếng đến nốt tiếp theo"
    live = coach(Question(question=question, daw="Ableton Live"), root=library)
    assert live.topic == "ref-live-midi-span"
    for prompt in ("ôn kiến thức", "nghe ví dụ A/B"):
        review = coach(Question(question=prompt, daw="FL Studio", previous=live.topic), root=library)
        assert review.sources == live.sources
    assert review.clips
    result = coach(Question(question="Xuất từng kênh thành WAV", daw="Ableton Live"), root=library)
    assert not result.sources and "Ableton Live" in result.summary
    explicit = coach(Question(question="Xuất từng kênh thành WAV trong FL Studio", daw="Ableton Live"), root=library)
    assert explicit.sources[0].id.startswith("fl-export:")


def test_no_stale_workstation_lesson_or_untrusted_preference(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        Question(question="Chopper", daw="FL Studio / private notes")
    cards = study_cards(tmp_path, include_daw=True, include_listening=True)
    from coach.mix_examples import LESSONS
    assert {card.topic for card in cards if card.listening} == {"ref-" + key for key in LESSONS}
    labels = {card.topic: card.daw for card in cards}
    assert labels["ref-fl-chopper"] == "FL Studio"
    assert labels["ref-live-midi-span"] == "Ableton Live"
    assert all(not daw for key, daw in labels.items() if key.startswith("ref-lm-"))
    kb.remove("fl-chopper", tmp_path)
    kb.rollback(tmp_path)
    assert all(card.topic != "ref-fl-chopper" for card in study_cards(tmp_path, include_listening=True))
    result = coach(Question(question="Cắt một nốt dài thành nhiều nốt ngắn", daw="FL Studio"), root=tmp_path)
    assert not result.sources


@pytest.mark.parametrize(("sid", "prompts"), [
    ("fl-transport", ["Bấm Play sao chỉ nghe một pattern chứ không chạy hết Playlist?", "Chuyển giữa PAT và SONG trong FL Studio"]),
    ("fl-tempo", ["Muốn đổi tempo dự án ở đâu?", "Tôi muốn gõ BPM theo nhịp tay"]),
    ("fl-meter", ["Đặt số chỉ nhịp trong FL ở đâu?", "Cách đổi dự án sang nhịp 3/4"]),
    ("fl-ppq", ["Đổi PPQ có làm lệch vị trí các nốt không?", "Chỉnh độ phân giải thời gian của dự án"]),
    ("fl-zip", ["Gom sample và FLP để mang sang máy khác", "Đóng gói project thành ZIP như thế nào"]),
    ("fl-pickup", ["Bật takeover mode cho núm xoay MIDI ở đâu?", "Núm MIDI nhảy giá trị khi vừa chạm vào"]),
    ("fl-ghost", ["Cho hiện nốt kênh khác để viết bass", "Bật ghost notes trong Piano roll"]),
    ("fl-slide", ["Muốn vẽ nốt slide cho 808 thì làm sao?", "Trượt cao độ một nốt đang ngân trong Piano roll"]),
    ("fl-transpose", ["Dịch cả câu lên một quãng tám", "Nâng toàn bộ nốt lên 1 octave trong Piano roll"]),
    ("fl-glue", ["Ghép hai nốt đang chạm nhau thành một tiếng", "Cách gộp hai nốt MIDI trên cùng hàng"]),
    ("fl-rack-group", ["Nhóm kênh trống vào cùng một nhóm trên Channel Rack", "Có thể lọc kênh chỉ xem bộ trống không?"]),
    ("fl-loop-steps", ["Lặp hàng trống ngắn trong một Pattern dài", "Dùng Loop step channels trên Channel Rack"]),
    ("fl-swing-mix", ["Muốn swing riêng bộ hi hat còn kick giữ thẳng", "Chỉnh Swing Mix cho nhiều kênh"]),
    ("fl-slip", ["Cách trượt nội dung Audio Clip trên Playlist", "Làm sao dịch tiếng nhưng giữ nguyên mép clip"]),
    ("fl-consolidate", ["Đóng băng track trên Playlist từ đầu bài", "Cách consolidate track trong FL"]),
])
def test_fl_manual_actions(library: Path, sid: str, prompts: list[str]) -> None:
    row = next(row for row in kb.catalog() if row["id"] == sid)
    for prompt in [*prompts, row["exercise"]["question"], row["objective"]]:
        result = coach(Question(question=prompt, daw="FL Studio"), root=library)
        assert result.sources and result.sources[0].id == sid + ":" + row["section"], prompt
        assert result.practice and result.verify and result.limitations


def test_standalone_ear_examples_do_not_require_changing_editors(library: Path) -> None:
    prompt = "Làm sao nghe ra nhiễu hồng khác nhiễu trắng?"
    lesson = coach(Question(question=prompt, daw="FL Studio"), root=library)
    assert lesson.topic == "ref-aud-noise-colour" and lesson.mix_prompt
    assert "ngay trong Coach" in lesson.next_action
    pair = coach(Question(question="Nghe ví dụ A/B", daw="FL Studio", previous=lesson.topic), root=library)
    assert len(pair.clips) == 2 and pair.sources == lesson.sources
    explicit = coach(Question(question=prompt + " Trong FL Studio", daw="Audacity"), root=library)
    assert not any(source.id.startswith("aud-") for source in explicit.sources)
