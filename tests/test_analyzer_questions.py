from unittest.mock import patch

import pytest

from coach.analyzer_questions import candidates, explain, resolve
from coach.audio import analyze
from coach.lesson_audio import lesson_demo
from coach.tutor import LocalOllama


@pytest.mark.parametrize("question,topics", [
    ("Mức LUFS và RMS?", ("Loudness", "Mức RMS")),
    ("true peak", ("Đỉnh nội suy",)),
    ("sample peak và true peak", ("Peak và clipping", "Đỉnh nội suy")),
    ("kiem tra triet pha", ("Gộp mono",)),
    ("Nang luong o dai tan nao?", ("Phân bố phổ",)),
    ("Bài tập thực hành", ("Bài tập và kiểm chứng",)),
    ("Hợp âm này có phải trưởng không?", ()),
    ("Đánh giá kỹ thuật thanh nhạc và LUFS", ()),
    ("peakish", ()),
])
def test_evidence_scope(question: str, topics: tuple[str, ...]) -> None:
    assert candidates(question) == topics
    assert resolve(question, "unrelated").topics == topics


def test_measurements_and_cpu_option() -> None:
    assert "im lặng khi cộng mono" in explain(analyze(lesson_demo("polarity")), "Gộp mono")
    assert "stereo" in explain(analyze(lesson_demo("gain")), "Gộp mono")
    assert "4×" in explain(analyze(lesson_demo("intersample_peak")), "Đỉnh nội suy")
    provider = LocalOllama(cpu_only=True)
    with patch.object(provider, "_request", side_effect=[
            {"model_info": {"architecture": "local"}}, {"message": {"content": '{"topic":"Loudness"}'}}]) as request:
        assert provider.route("model", "LUFS", {}, ["Loudness"]) == "Loudness"
        assert "options" not in request.call_args_list[0].args[1]
        assert request.call_args_list[1].args[1]["options"]["num_gpu"] == 0
    with patch.object(provider, "_request", side_effect=TimeoutError):
        with pytest.raises(ValueError, match="CPU"):
            provider.route("model", "LUFS", {}, ["Loudness"])
