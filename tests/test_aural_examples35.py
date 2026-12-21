"""Verify audible cues from the samples, independently of the clip labels."""
import numpy as np
from numpy.typing import NDArray
import pytest

from coach.mix_examples import RATE, render

Signal = NDArray[np.float32]


def peak_hz(x: Signal, at: float, width: float = .2) -> int:
    middle, half = round(at * RATE), round(width * RATE / 2)
    part = x[middle - half:middle + half]
    return int(np.argmax(abs(np.fft.rfft(part * np.hanning(len(part)), n=RATE))))


def test_sweep_endpoints_and_midpoints_are_distinct() -> None:
    a, b = render("aud-chirp")
    for x, center in ((a, 500), (b, 400)):
        assert peak_hz(x, .05, .08) == pytest.approx(200, abs=13)
        assert peak_hz(x, 1.5) == pytest.approx(center, abs=2)
        assert peak_hz(x, 2.95, .08) == pytest.approx(800, abs=20)


def test_noise_octave_power() -> None:
    for x, expected in zip(render("aud-noise-colour"), (2, 1), strict=True):
        power = abs(np.fft.rfft(x)) ** 2
        ratio = power[3000:6000].sum() / power[1500:3000].sum()
        assert ratio == pytest.approx(expected, rel=.13)


@pytest.mark.parametrize("source,hz", [("aud-tone-colour", 220), ("aud-hard-clip", 250)])
def test_odd_harmonic_with_fixed_fundamental(source: str, hz: int) -> None:
    a, b = render(source)
    for x, changed in ((a, False), (b, True)):
        assert peak_hz(x, 1) == hz
        spectrum = abs(np.fft.rfft(x[RATE:2*RATE]))
        assert spectrum[2*hz] < .001 * spectrum[hz]
        assert (spectrum[3*hz] > .1 * spectrum[hz]) == changed
    if source == "aud-hard-clip":
        assert np.mean(b == b.max()) > .2


def test_beats_and_tremolo_have_distinct_spectral_causes() -> None:
    for source in ("aud-tremolo", "unsw-beats"):
        for x, rate in zip(render(source), (2, 5), strict=True):
            part = x[RATE:2*RATE]
            env = np.sqrt(np.mean(part.reshape(100, -1)**2, axis=1))
            assert np.argmax(abs(np.fft.rfft(env))[1:]) + 1 == rate
            bins = abs(np.fft.rfft(part))
            # A pair of pure tones vs. a modulated carrier with two sidebands.
            count = 2 if source == "unsw-beats" else 3
            assert np.count_nonzero(bins > bins.max() * .05) == count


def test_reversal_and_echo_time() -> None:
    a, b = render("aud-reverse")
    np.testing.assert_array_equal(a, b[::-1])
    assert np.argmax(abs(a)) < .2 * RATE
    for x, seconds in zip(render("aud-echo-gap"), (.25, .5), strict=True):
        peak = np.max(np.abs(x.reshape(-1, RATE // 4)), axis=1)
        step = round(seconds * 4)
        np.testing.assert_allclose(peak[::step] / peak[0], .6 ** np.arange(len(peak[::step])), rtol=1e-4)
        if step == 2:
            assert not peak[1::2].any()


def test_moving_filter_and_tape_speed() -> None:
    a, b = render("aud-wah")
    for x, cycles in ((a, 1), (b, 2)):
        centers = [peak_hz(x, (i+.5)/16, .05) for i in range(16)]
        assert max(centers) - min(centers) > 600
        assert np.argmax(abs(np.fft.rfft(centers))[1:]) + 1 == cycles
    a, b = render("aud-speed-pitch")
    for x, pitch, gap in ((a, 220, 1), (b, 440, .5)):
        assert peak_hz(x, .08, .08) == peak_hz(x, .08 + gap, .08) == pitch
        assert not np.any(x[round((gap+.45)*RATE):])
    np.testing.assert_array_equal(a[::2], b[:len(b)//2])
