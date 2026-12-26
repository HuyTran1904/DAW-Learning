from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb
from coach.intent import fold
from test_mix_coach import wav


@pytest.fixture(scope="module")
def root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("editor_choice")


QUESTION = "Dùng FL Studio và Audacity, trượt nội dung clip mà giữ nguyên hai mép thế nào?"


def test_conflicting_editors_do_not_guess_or_reuse_old_audio(root: Path) -> None:
    question = Question(question=QUESTION, daw="FL Studio", previous="mono", marker=[1., 2.])
    reply = coach(question, root=root)
    assert reply.topic == "choose-editor" and set(reply.choices) == {"Audacity", "FL Studio"}
    assert reply.scope == "missing" and not reply.sources and not reply.clips and not reply.observations
    assert not kb.search(QUESTION, root, daw="FL Studio")[1]
    for choice in reply.choices:
        answer = coach(Question(question=QUESTION, daw="FL Studio", editor_choice=choice), root=root)
        if choice == "FL Studio":
            assert answer.sources[0].id.startswith("fl-slip:")
            assert answer.mix_prompt
        else:
            assert not any(s.id.startswith("fl-") for s in answer.sources)
    unrelated = coach(Question(question=QUESTION, editor_choice="Ableton Live"), root=root)
    assert unrelated.scope == "missing" and unrelated.choices == reply.choices


@pytest.mark.parametrize("text", [
    "Mình dùng FL Studio chứ không dùng Audacity, trượt nội dung clip giữ nguyên hai mép thế nào?",
    "Từ Ableton Live chuyển sang FL Studio, trượt nội dung clip mà giữ nguyên hai mép",
    "Mình dùng FL, không phải Audacity. Slip Edit để làm gì?",
])
def test_explicit_new_target_wins_over_old_editor(text: str, root: Path) -> None:
    result = coach(Question(question=text, daw="Audacity"), root=root)
    assert result.sources and result.sources[0].id.startswith("fl-slip:")


def test_editor_choice_cannot_override_a_single_tool_or_an_abx_guard(root: Path) -> None:
    answer = coach(Question(question="Slip Edit trong Audacity", editor_choice="FL Studio"), root=root)
    assert not any(s.id.startswith("fl-") for s in answer.sources)
    blocked = coach(Question(question=QUESTION + " X là A hay B?", editor_choice="FL Studio"), root=root)
    assert not blocked.sources and not blocked.clips and not blocked.choices


def test_editor_is_not_selected_for_an_explicit_comparison(root: Path) -> None:
    answer = coach(Question(question="So sánh compressor trong FL Studio và Audacity"), root=root)
    assert answer.topic != "choose-editor"


@pytest.mark.parametrize("text", [
    "Em không dùng FL Studio, trượt nội dung clip thế nào?",
    "Không dùng FL hoặc Audacity thì chỉnh swing riêng từng kênh ở đâu?",
    "Không phải FL Studio, cũng không dùng Audacity, làm sao lặp kênh?",
])
def test_excluded_workstation_is_not_an_implicit_fallback(text: str, root: Path) -> None:
    result = coach(Question(question=text, daw="FL Studio"), root=root)
    assert result.scope == "missing" and not result.sources and not result.clips
    assert "phần mềm nào" in result.summary
    assert "FL Studio" not in result.choices and "Audacity" not in result.choices
    assert not kb.search(text, root, daw="FL Studio")[1]


@pytest.mark.parametrize("question,source", [
    ("Xuất WAV từ FL Studio sang Audacity thế nào?", "fl-render"),
    ("Xuất từng kênh Mixer từ FL sang Ableton Live", "fl-export"),
    ("Trong FL Studio, em có thể xuất từng kênh Mixer làm WAV để mở trong Ableton Live không?", "fl-export"),
    ("FL Studio xuất MIDI sang Ableton Live thế nào?", "fl-midi-export"),
    ("Xuất MIDI từ FL Studio để chuyển sang Ableton Live", "fl-midi-export"),
    ("Nhập file MIDI từ Ableton Live vào FL Studio, tránh ghi đè nốt cũ thế nào?", "fl-import"),
    ("Nhập file MIDI vào FL Studio từ Ableton Live, làm sao tránh ghi đè nốt cũ?", "fl-import"),
    ("Từ Audacity sang FL Studio làm sao dùng Slip Edit?", "fl-slip"),
    ("Em vừa thu giọng trong Audacity, muốn kéo vào FL Studio để dùng NewTone chỉnh riêng một nốt hát", "fl-tune-note"),
    ("Em đã xuất WAV từ Audacity, giờ trong FL Studio trượt nội dung clip mà giữ nguyên hai mép thế nào?", "fl-slip"),
    ("Em đã xuất WAV từ Audacity, giờ trong FL Studio muốn tạo automation clip", "fl-automation"),
    ("Em vừa xuất WAV trong FL Studio, giờ vào Audacity giảm tiếng quạt bằng Noise Reduction thế nào?", "aud-noise-reduction"),
    ("Mình thu ở FL Studio rồi sửa trong Audacity, cách giảm tiếng quạt bằng Noise Reduction?", "aud-noise-reduction"),
    ("Em đã xuất WAV từ FL Studio sang Audacity, làm sao giảm tiếng quạt bằng Noise Reduction?", "aud-noise-reduction"),
    ("Em đã xuất WAV từ Audacity sang FL Studio, giờ trượt nội dung clip thế nào?", "fl-slip"),
    ("Em vừa xuất MIDI từ Ableton Live sang FL Studio, làm sao dùng Slip Edit?", "fl-slip"),
    ("Từ FL Studio sang Audacity làm sao xuất WAV?", "fl-render"),
    ("Em đã nhập MIDI từ Ableton Live vào FL Studio, giờ tạo đường automation clip thế nào?", "fl-automation"),
])
def test_directed_workflow_resolves_the_requested_operation(question: str, source: str, root: Path) -> None:
    for prompt in (question, fold(question)):
        wrong = "FL Studio" if source.startswith("aud-") else "Audacity"
        q = Question(question=prompt, daw=wrong, editor_choice=wrong, previous="ref-fl-quant")
        result = coach(q, root=root)
        assert result.scope == "knowledge" and result.sources[0].id.startswith(source + ":")
        hits = kb.search(prompt, root, daw=wrong)[1]
        assert hits and hits[0]["id"] == source


@pytest.mark.parametrize("text", [
    "Xuất WAV ở FL Studio hay Audacity?",
    "Em mở FL Studio và Audacity để xuất WAV",
    "Từ FL Studio sang Audacity hay Ableton Live để chỉnh?",
    "Nhập MIDI từ Ableton Live vào FL Studio rồi xuất WAV từ FL Studio như thế nào?",
    "Xuất MIDI từ FL Studio rồi nhập vào Ableton Live thế nào?",
])
def test_do_not_pick_an_editor_for_alternatives_or_two_open_tasks(text: str, root: Path) -> None:
    reply = coach(Question(question=text, daw="FL Studio"), root=root)
    assert reply.topic == "choose-editor" and not reply.sources


def test_directed_workflow_cannot_hide_measurement_or_reveal_abx(root: Path) -> None:
    past = "Em đã xuất WAV từ Audacity, giờ trong FL Studio "
    q = Question(question=past + "đo RMS bản thu của em từ 1 đến 3 giây")
    reply = coach(q, wav(), root=root)
    assert reply.scope == "level" and reply.listen_window == [1., 3.]
    blocked = coach(Question(question=past + "dùng Slip Edit, X là A hay B?"), root=root)
    assert not blocked.sources and not blocked.clips and not blocked.choices


@pytest.mark.parametrize("other", ["Ableton Live", "Audacity"])
def test_project_transfer_asks_what_to_preserve(other: str, root: Path) -> None:
    prompt = f"Muốn đưa project từ FL Studio sang {other} phải làm sao?"
    request = Question(question=prompt, previous="ref-fl-quant", daw="FL Studio")
    reply = coach(request, root=root)
    assert reply.scope == "missing" and reply.topic == "transfer-fl"
    assert not reply.sources and not reply.clips and not kb.search(prompt, root)[1]
    assert len(reply.choices) == 3 and reply.limitations
    for choice, expected in zip(reply.choices, ["fl-render", "fl-export", "fl-midi-export"], strict=True):
        q = Question(question=choice, previous=reply.topic, daw="Audacity")
        result = coach(q, root=root)
        assert result.scope == "knowledge" and result.sources[0].id.startswith(expected + ":")
    typed = Question(question="Em muốn từng kênh", previous=reply.topic)
    assert coach(typed, root=root).sources[0].id.startswith("fl-export:")
    switch = Question(question="Noise Reduction trong Audacity", previous=reply.topic)
    assert coach(switch, root=root).sources[0].id.startswith("aud-noise-reduction:")


def test_no_export_from_the_wrong_side_and_no_revoked_source(tmp_path: Path) -> None:
    reverse = Question(question="Chuyển dự án từ Ableton Live sang FL Studio", daw="FL Studio")
    result = coach(reverse, root=tmp_path)
    assert result.scope == "missing" and not result.choices and not result.sources
    kb.remove("fl-export", tmp_path)
    reply = coach(Question(question="Từng kênh", previous="transfer-fl"), root=tmp_path)
    assert not reply.sources and not reply.observations
