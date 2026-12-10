from unittest.mock import patch

import numpy as np
import pytest

from coach.audio import analyze
from coach.tutor import LocalOllama, lesson_for, measurements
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
