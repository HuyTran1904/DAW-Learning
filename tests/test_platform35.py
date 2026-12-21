"""Do not teach a different workstation's controls to a beginner."""
from pathlib import Path

import pytest

from coach import hybrid, knowledge as kb
from coach.review import Encoder


@pytest.mark.parametrize(("host","question"), [
    ("REAPER", "Trong Reaper làm sao ghi MIDI từ bàn phím?"),
    ("Cubase", "Trong Cubase chỉnh Noise Gate bị cụt đuôi chữ bằng Hold thế nào?"),
    ("Logic Pro", "Đặt điểm điều khiển trên Filter Curve EQ trong Logic Pro ra sao?"),
    ("Adobe Audition", "Cách lấy mẫu nhiễu để giảm tiếng quạt đều trong Adobe Audition?"),
    ("GarageBand", "Dùng compressor trong GarageBand với ratio 4:1"),
    ("Studio One", "Studio One tạo automation clip như thế nào?"),
    ("Pro Tools", "Ghi MIDI trong Pro Tools"),
    ("Bitwig", "Bitwig có cần chọn MIDI Input không?"),
])
def test_missing_workstation_steps(host: str, question: str, tmp_path: Path) -> None:
    assert not kb.search(question, tmp_path)[1]
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    answer = coach(Question(question=question), root=tmp_path)
    assert answer.scope == "missing" and host in answer.summary
    assert not answer.sources and not answer.observations
    assert "nguyên lý" in answer.next_action
    assert answer.limitations and "đầu vào" not in answer.reflection


def test_explicit_platform_change_does_not_replay_previous_instructions(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    before = coach(Question(question="Ghi nốt MIDI trong FL Studio"), root=tmp_path)
    assert before.topic and before.sources
    change = coach(Question(question="Giải thích đơn giản hơn trong Cubase",
                            previous=before.topic), root=tmp_path)
    assert change.scope == "missing" and "Cubase" in change.summary
    assert not change.topic and not change.sources
    again = coach(Question(question="Vì sao?", previous=change.topic), root=tmp_path)
    assert not again.sources


@pytest.mark.parametrize(("first","host"), [
    ("Ghi nốt MIDI trong FL Studio", "FL Studio"),
    ("Khử tiếng ồn nền trong Audacity", "Audacity"),
])
def test_explicit_same_platform_keeps_valid_follow_up(first: str, host: str, tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    before = coach(Question(question=first), root=tmp_path)
    after = coach(Question(question=f"Giải thích đơn giản hơn trong {host}",
                           previous=before.topic), root=tmp_path)
    assert before.sources and before.sources == after.sources


def test_theory_does_not_require_a_specific_workstation(tmp_path: Path) -> None:
    for host in ("REAPER", "Audacity", "FL Studio", "Cubase"):
        assert kb.search(f"Trong {host} phân biệt nhịp 6/8 và 3/4 ra sao?", tmp_path)[1][0]["id"] == "mt-meter"


def test_wrong_workstation_cannot_reenter_through_vectors(tmp_path: Path) -> None:
    model = Encoder("fixture", "0"*64, "MIT", 2, lambda texts: [[1.,0.] for _ in texts])
    for host in ("Audacity", "Cubase", "Ableton Live"):
        _, variants = hybrid.compare(f"Chỉnh reverb trong {host}", tmp_path, model)
        assert not any(r["id"].startswith("fl-") or r.get("daw")=="FL Studio"
                       for rows in variants.values() for r in rows)


@pytest.mark.parametrize("question", [
    "Trong Audacity, chỗ nào làm giảm tiếng ồn?",
    "Khử tiếng ồn nền trong Audacity thế nào?",
    "Lọc tạp âm đều bằng Audacity",
])
def test_steady_noise_differs_from_a_click(question: str, tmp_path: Path) -> None:
    assert kb.search(question, tmp_path)[1][0]["id"] == "aud-noise-reduction"
    assert kb.search("Click Removal trong Audacity", tmp_path)[1][0]["id"] == "aud-click"
