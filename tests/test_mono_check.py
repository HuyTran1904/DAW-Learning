from io import BytesIO
import json

import numpy as np
import pytest
import soundfile as sf

from coach.audio import analyze
from coach.grading_examples import example
from coach.mono_check import weakest_mono, mono_measurement, mono_preview
from test_audio import wav


def test_mono_players_preserve_center_and_cancel_only_the_reversed_layer() -> None:
    _, a, b, _ = example("mixing")
    for data, expected in ((a, 0.), (b, .2)):
        report = analyze(data)
        stereo, mono = mono_preview(report, [.5, 1.])
        original, rate = sf.read(BytesIO(stereo))
        folded, _ = sf.read(BytesIO(mono))
        np.testing.assert_array_equal(original, report.samples[rate//2:rate])
        np.testing.assert_array_equal(folded[:,0], folded[:,1])
        spectrum = abs(np.fft.rfft(folded[:,0]))*2/len(folded)
        assert spectrum[110] == pytest.approx(.1,abs=.0001)
        assert spectrum[330] == pytest.approx(expected,abs=.0001)


def test_complete_cancellation_at_tail_and_unusable_inputs() -> None:
    tone = .2*np.sin(2*np.pi*330*np.arange(60000)/48000)
    right = tone.copy()
    right[-24000:] *= -1
    stereo = analyze(wav(np.column_stack((tone,right))))
    hit = weakest_mono(stereo)
    assert hit and hit["window_s"] == [.75,1.25]
    assert hit["cancelled"] and hit["mono_delta_db"] is None
    json.dumps(hit, allow_nan=False)
    for samples in (tone, np.zeros((48000,2)), np.ones((8000,2))*.1):
        assert weakest_mono(analyze(wav(samples))) is None
    with pytest.raises(ValueError,match="stereo"):
        mono_measurement(stereo, [1.,1.5])


def test_ignore_near_silent_cancellation() -> None:
    tone = .2*np.sin(2*np.pi*220*np.arange(24000)/48000)
    left = np.r_[tone,.01*tone]
    right = np.r_[tone,-.01*tone]
    hit = weakest_mono(analyze(wav(np.column_stack((left,right)))))
    assert hit and hit["window_s"] == [0.,.5] and not hit["cancelled"]
