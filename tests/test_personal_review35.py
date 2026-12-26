"""An editing history is not evidence about the learner's render."""
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach, needs_audio
from coach import knowledge as kb
from coach.intent import fold
from test_mix_coach import wav


@pytest.fixture(scope="module")
def root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("personal_review")


@pytest.mark.parametrize("text,skill,window", [
    ("Em dùng PEQ2 trong FL, đo peak bản thu của em ở giây 3", "peak", [3., 3.5]),
    ("Mình dùng Automation Clip, đo RMS bản mix của mình từ 1 đến 3 giây", "level", [1., 3.]),
    ("Kiểm tra mono file này sau khi quantize trong FL Studio ở 4s", "mono", [4., 4.5]),
    ("Bản thu của em có bị clipping sau khi xuất WAV trong FL Studio không?", "peak", []),
    ("Mình dùng Fruity Limiter, bản mix của mình có bị vỡ tiếng không?", "peak", []),
    ("Sau khi export WAV, đo giùm em LUFS của bản mix này", "level", []),
])
def test_measure_instead_of_repeating_the_procedure(
    root: Path, text: str, skill: str, window: list[float],
) -> None:
    for variant in (text, fold(text)):
        q = Question(question=variant, daw="FL Studio", previous="mono", marker=[6., 7.])
        assert needs_audio(q)
        absent = coach(q, root=root)
        assert absent.scope == "missing" and absent.missing_inputs
        assert not absent.sources and not absent.observations
        assert not kb.search(variant, root)[1]
        measured = coach(q, wav(), root=root)
        assert measured.scope == skill and measured.observations and measured.clips
        assert measured.limitations and measured.verify
        if window:
            assert measured.listen_window == window
            assert all([o.start, o.end] == window for o in measured.observations)
        if skill == "peak":
            assert measured.observations[0].value == pytest.approx(-6.02, abs=.01)


@pytest.mark.parametrize("text,need", [
    ("Hi-hat của em có bị lệch nhịp sau khi quantize không?", "MIDI"),
    ("FL Studio, giọng hát của em có bị chìm dưới beat không?", "stem"),
    ("Em hát có phô ở giây 2 sau khi dùng Pitcher không?", "MIDI"),
    ("Em dùng NewTone, giọng của em có bị sai tông không?", "MIDI"),
])
def test_specific_evidence_before_diagnosis(root: Path, text: str, need: str) -> None:
    q = Question(question=text, daw="FL Studio", previous="timing")
    result = coach(q, wav(), root=root)
    assert not result.topic
    assert not needs_audio(q)
    assert result.scope == "missing" and need in str(result.missing_inputs)
    assert not result.sources and not result.clips and not result.observations
    assert not kb.search(text, root)[1]


@pytest.mark.parametrize("text,source", [
    ("Em muốn học dùng PEQ2 để cắt trầm trong FL Studio", "fl-peq2"),
    ("Làm sao để xuất WAV bản mix của mình trong FL Studio?", "fl-render"),
    ("Cách quantize hi-hat của em trong FL Studio", "fl-quant"),
    ("Em muốn chuyển giọng hát của em thành MIDI bằng NewTone", "fl-tune-score"),
    ("Fruity Limiter để làm gì trong FL Studio?", "fl-limiter"),
])
def test_tutorial_does_not_require_a_render(root: Path, text: str, source: str) -> None:
    q = Question(question=text, daw="FL Studio")
    result = coach(q, root=root)
    assert result.sources and result.sources[0].id.startswith(source + ":")


@pytest.mark.parametrize("text,source", [
    ("Trong FL Studio, trượt nội dung clip mà giữ nguyên hai mép", "fl-slip"),
    ("Làm sao cắt nhiều clip đúng một vạch?", "fl-slice-fill"),
    ("Slip Edit trong FL Studio để làm gì với audio clip?", "fl-slip"),
])
def test_audio_clip_is_not_clipping(root: Path, text: str, source: str) -> None:
    q = Question(question=text, daw="FL Studio")
    assert not needs_audio(q)
    result = coach(q, wav(), root=root)
    assert result.scope == "knowledge" and result.sources[0].id.startswith(source + ":")
    assert not result.observations


def test_multiple_checks_need_a_priority(root: Path) -> None:
    q = Question(question="Sau PEQ2, đo LUFS và peak bản mix của em")
    answer = coach(q, wav(), root=root)
    assert not needs_audio(q) and not answer.sources and not answer.clips
    assert "trước" in answer.summary and answer.scope == "missing"


@pytest.mark.parametrize("time", ["-1s", "4s đến 2s", "giây 3 và 4", "0:61"])
def test_invalid_time_remains_invalid_after_naming_a_plugin(root: Path, time: str) -> None:
    q = Question(question="Sau PEQ2, kiểm tra mono bản thu của em ở " + time)
    assert not needs_audio(q)
    result = coach(q, wav(), root=root)
    assert result.scope == "missing" and not result.clips and not result.sources
