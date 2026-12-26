from pathlib import Path

import pytest

from coach import knowledge as kb
from coach.review import can_embed, teaching_fields_present


@pytest.mark.parametrize("question,sid", [
    ("ProQ4 spectral dynamics", "ff-q-spectral"),
    ("Lọc trầm ở side chain của Pro C3 trong FL Studio", "ff-c-sidechain"),
    ("Pro-L 2 true peak khi chạy trong Ableton Live", "ff-l-truepeak"),
    ("Pro L2 hiển thị integrated LUFS", "ff-l-loudness"),
    ("pro ds split band cho vocal", "ff-ds-split"),
    ("FabFilter ProR2 Decay Rate EQ", "ff-r-decay"),
    ("Pro-MB attack tính bằng phần trăm?", "ff-mb-time"),
])
def test_named_processor_and_control(question: str, sid: str, tmp_path: Path) -> None:
    hits = kb.search(question, tmp_path)[1]
    assert hits and hits[0]["id"] == sid
    assert all(hit["id"].split("-")[:2] == sid.split("-")[:2] for hit in hits)


@pytest.mark.parametrize("question", [
    "Đo true peak", "Giảm âm xì", "Global Bypass", "Chỉnh attack trên snare",
    "EQ động trong FL Studio", "Lọc trầm bên sidechain của compressor",
    "Pro-Q 3 có Spectral Dynamics không?", "Pro-C 2 Range", "Pro-L 1 dither",
    "Có thể chỉnh attack trong Pro Tools không?", "Xem biểu đồ knee trên phần mềm khác",
])
def test_product_only_when_explicit_and_version_supported(question: str, tmp_path: Path) -> None:
    assert not any(r["id"].startswith("ff-") for r in kb.search(question, tmp_path)[1])


def test_verified_mixing_lessons_are_reference_only() -> None:
    rows = [r for r in kb.catalog() if r["id"].startswith("ff-")]
    assert len({r["url"] for r in rows}) == len(rows) == 32
    assert all(teaching_fields_present(r) and not can_embed(r) for r in rows)
    assert all(r["url"].startswith("https://www.fabfilter.com/help/") for r in rows)
    assert len({r["exercise"]["check"] for r in rows}) == len(rows)


def test_processor_lesson_is_optional_scoped_and_revocable(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    q = Question(question="Trong Pro-Q 4 cách dùng Dynamic EQ?", level="new")
    reply = coach(q, root=tmp_path)
    assert reply.sources[0].id.startswith("ff-q-dynamic:")
    assert "Pro-Q 4" in reply.next_action
    assert "không cần mua" in reply.next_action.lower()
    assert "EQ có sẵn" in reply.practice
    follow = Question(question="Tại sao lại như vậy?", previous=reply.topic)
    deep = coach(follow, root=tmp_path)
    assert deep.sources == reply.sources and deep.explanation != reply.explanation
    assert not deep.observations and not deep.clips
    wrong = coach(Question(question="Pro-Q 3 có Spectral Dynamics không?", previous=reply.topic), root=tmp_path)
    assert not wrong.sources and "Pro-Q 3" in wrong.summary and "Pro-Q 4" in wrong.next_action
    kb.remove("ff-q-dynamic", tmp_path)
    assert not coach(follow, root=tmp_path).sources
    assert not coach(q, root=tmp_path).sources


def test_metering_topic_cannot_bypass_missing_audio_check(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    answer = coach(Question(question="Đo peak tại 0:30 với Pro-L 2"), root=tmp_path)
    assert answer.scope == "missing" and not answer.sources and not answer.observations


@pytest.mark.parametrize("query", [
    "Hạ 96 kHz xuống 44.1 kHz bằng scipy mà giữ cao độ",
    "Scipy đổi tốc độ lấy mẫu của WAV",
    "Chuyển audio từ 44100 Hz sang 48000 Hz với scipy",
])
def test_sample_rate_conversion_across_units(query: str, tmp_path: Path) -> None:
    question = "Em mới học sản xuất âm nhạc. " + query + " cho em ví dụ dễ hiểu"
    assert kb.search(question, tmp_path)[1][0]["id"] == "resample"


def test_two_eq_bands_are_not_a_sample_rate_conversion() -> None:
    assert "resample" not in kb.expand_music("Scipy chuyển bộ lọc EQ từ 2 kHz sang 4 kHz")
