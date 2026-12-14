import json
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from coach.audio import analyze
from coach.tutor import LocalOllama, answers, lesson_for, measurements
from test_audio import wav


@pytest.mark.parametrize("value,title", [(0, "Đường đi tín hiệu"), (1, "Gain staging"), (.2, "Cân bằng âm lượng")])
def test_card_uses_measured_evidence(value, title):
    report = analyze(wav(np.full(256, float(value))))
    assert lesson_for(report).title == title
    evidence = measurements(report)
    assert evidence["integrated_lufs"] is None
    assert evidence["sample_peak_fs"] == pytest.approx(value)
    assert set(evidence) == {"format", "sample_peak_fs", "rms_fs", "full_scale_samples", "integrated_lufs"}


def test_local_provider_accepts_only_prepared_questions():
    report = analyze(wav(np.zeros(256)))
    lesson = lesson_for(report)
    provider = LocalOllama()
    for index in [1, 99]:
        replies = [{"model_info": {"general.architecture": "test"}},
                   {"message": {"content": '{"index":%d}' % index}}]
        with patch.object(provider, "_post", side_effect=replies):
            if index == 1:
                assert provider.choose("local", measurements(report), lesson) == lesson.questions[1]
            else:
                with pytest.raises(ValueError):
                    provider.choose("local", measurements(report), lesson)
    with patch.object(provider, "_post", return_value={"remote_host": "example.org"}) as post:
        with pytest.raises(ValueError):
            provider.choose("remote", measurements(report), lesson)
        post.assert_called_once_with("/api/show", {"model": "remote"})


@pytest.mark.parametrize("selected,expected", [
    ("Loudness", "Loudness"),
    ("__unsupported__", None),
    ("invented measurement", ValueError),
])
def test_grounded_router_can_decline_unsupported_questions(selected, expected):
    report = analyze(wav(np.zeros(256)))
    topics = list(answers(report))
    provider = LocalOllama()
    replies = [{"model_info": {"general.architecture": "test"}},
               {"message": {"content": json.dumps({"topic": selected})}}]
    with patch.object(provider, "_post", side_effect=replies) as post:
        if expected is ValueError:
            with pytest.raises(ValueError):
                provider.route("local", "Bản này có hợp âm gì?", measurements(report), topics)
        else:
            assert provider.route("local", "Bản này có hợp âm gì?", measurements(report), topics) == expected
        options = post.call_args.args[1]["format"]["properties"]["topic"]["enum"]
        assert options == [*topics, "__unsupported__"]


def test_tutor_does_not_report_a_zero_energy_band_as_dominant():
    report = analyze(wav(np.zeros(256)))
    report.bands = {"20–60 Hz": 0.0, "60–250 Hz": 0.0}
    assert "Chưa đủ dữ liệu để đánh giá" in answers(report)["Phân bố phổ"]
    assert "Tệp im lặng" in answers(report)["Loudness"]


def test_oversized_ollama_reply_rejected_even_with_valid_json_prefix():
    conn = MagicMock()
    response = conn.getresponse.return_value
    response.status = 200
    response.read.side_effect = lambda size: b"{}".ljust(size, b" ")
    with patch("coach.tutor.HTTPConnection", return_value=conn):
        with pytest.raises(ValueError, match="dung lượng"):
            LocalOllama()._post("/api/show", {"model": "local"})
    conn.close.assert_called_once()
