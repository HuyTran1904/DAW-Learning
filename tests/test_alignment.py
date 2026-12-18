import numpy as np
import pytest

from coach.alignment import align, estimate_delay
from coach.audio import Report, analyze
from coach.version_pair import comparison_cues, render_pair
from tests.test_version_pair import wav


def performance(rate: int, silence: float, gain: float = .3) -> Report:
    t = np.arange(5 * rate) / rate
    env = sum(np.exp(-((t - beat) / .045)**2) for beat in (.2, .53, 1.1, 1.29, 2.6, 3.4, 4.7))
    x = np.pad(gain * env * np.sin(2*np.pi*440*t), (round(silence * rate), 0))
    return analyze(wav(np.column_stack([x, -x]), rate))


@pytest.mark.parametrize("delay", [-335, 0, 205, 1250])
def test_offset_with_different_rates_and_opposite_channels(delay: int) -> None:
    a = performance(44100, max(-delay, 0) / 1000)
    b = performance(16000, max(delay, 0) / 1000, .1)
    guess = estimate_delay(a, b)
    assert guess.delay_ms == delay and guess.evidence and guess.limitation and guess.check
    pair = align(a, b, delay)
    assert pair.duration == pytest.approx(5)
    at, bt = pair.times(.5)
    assert bt - at == pytest.approx(delay / 1000, abs=1/44100)


def test_render_measure_and_store_on_original_time() -> None:
    a, b = performance(16000, 0), performance(16000, .25)
    b.samples[20000:28000] *= .5
    assert estimate_delay(a, b).delay_ms == 250
    pair = align(a, b, 250)
    cue = comparison_cues(pair.a, pair.b, (0, 0))[0]
    assert pair.times(cue.start) == (1., 1.25)
    first, second = render_pair(pair.a, pair.b, 1., 1.5, (0, 0), False)
    np.testing.assert_array_equal(analyze(first).samples * .5, analyze(second).samples)
    with pytest.raises(ValueError):
        pair.times(-1)
    for invalid in (-4600, 4800, np.nan, np.inf):
        with pytest.raises(ValueError):
            align(a, b, invalid)


def test_declines_ambiguous_or_missing_evidence() -> None:
    t = np.arange(64000) / 16000
    tone = .25 * np.sin(2 * np.pi * 440 * t)
    for x in (tone, tone[:16000], tone * 0, tone * (t % .5 < .2)):
        report = analyze(wav(x))
        assert estimate_delay(report, report).delay_ms is None
