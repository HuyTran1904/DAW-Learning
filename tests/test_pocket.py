from io import BytesIO

import numpy as np
import pytest
import soundfile as sf

from coach.audio import analyze
from coach.pocket import choose_beats, remeasure, valid_beats
from coach.rhythm_preview import click_preview
from tests.test_pulse_grid import click_wav


def test_compare_same_grid_even_if_revision_is_earlier() -> None:
    a = choose_beats(np.array([.27, .77, 1.27, 1.77]), 120, .24, 2.)
    assert a and a["window_s"] == [0, 1.49]
    take = analyze(click_wav(44100, np.array([.21, .72, 1.23, 1.74])))
    b = remeasure(take, a["window_s"], a)
    assert b["errors_ms"] == pytest.approx([-30, -20, -10], abs=.01)
    assert valid_beats(b, 120, .24, a["window_s"], 0)
    assert not valid_beats(b, 120, .23, a["window_s"], 0)
    assert not valid_beats(b, 120, .24, a["window_s"], 1)
    assert not valid_beats(dict(b, window_median_ms=0), 120, .24, a["window_s"], 0)
    assert not valid_beats(dict(b, attacks_s=[None]*3), 120, .24, a["window_s"], 0)


@pytest.mark.parametrize("attacks", [[.2, 1.2, 1.7, 2.2], [.2, .7, .85, 1.2, 1.7]])
def test_no_substitution_when_a_beat_is_missing_or_ambiguous(attacks: list[float]) -> None:
    a = choose_beats(np.array([.2, .7, 1.2]), 120, .2, 2.)
    assert a
    take = analyze(click_wav(16000, np.array(attacks)))
    with pytest.raises(ValueError, match="đúng một tiếng"):
        remeasure(take, a["window_s"], a)


def test_skip_ambiguous_first_beat_and_bound_metronome() -> None:
    assert choose_beats(np.array([.2, .3, .7, 1.2]), 120, .2, 2.) is None
    a = choose_beats(np.array([.2, .3, .7, 1.2, 1.7]), 120, .2, 2.)
    assert a and a["first_beat"] == 1
    take = analyze(click_wav(16000, np.array([.73, 1.23, 1.73, 2.23])))
    start, end = a["window_s"]
    clips = [click_preview(take, 120, .2, start, end=end, click_enabled=enabled, common_peak=.5)
             for enabled in (True, False)]
    wet, dry = [sf.read(BytesIO(clip))[0] for clip in clips]
    assert len(wet) == len(dry) == 24000
    np.testing.assert_allclose(dry, take.samples[7200:31200, 0]*.75, atol=2e-7)
    clicks = np.flatnonzero(abs(wet-dry) > .001)
    np.testing.assert_allclose(clicks[np.r_[True, np.diff(clicks)>100]]/16000, [.25, .75, 1.25], atol=.003)
