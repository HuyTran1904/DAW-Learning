from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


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
