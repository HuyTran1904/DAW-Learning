"""Check the rendered sample values rather than the score or user interface."""
import numpy as np
from numpy.typing import NDArray
import pytest

from coach.mix_examples import RATE, render

Audio = NDArray[np.float32]


def segment(x: Audio, start: int, end: int) -> Audio:
    return x[start*RATE//1000:end*RATE//1000]


def peak(x: Audio, start: int, end: int) -> float:
    return float(np.max(np.abs(segment(x, start, end))))


def frequency(x: Audio, start: int, length: int = 200) -> int:
    samples = segment(x, start, start+length)
    return int(np.argmax(np.abs(np.fft.rfft(samples * np.hanning(len(samples)), n=RATE))))


def attacks(x: Audio) -> list[int]:
    sounding = np.flatnonzero(abs(x) > 1e-8)
    chunks = np.split(sounding, np.flatnonzero(np.diff(sounding) > RATE//100) + 1)
    return [round(int(c[0])*1000/RATE) for c in chunks]


def test_timing_and_note_lengths() -> None:
    a, b = render("fl-quant")
    assert attacks(a) == [0, 375, 670, 1125, 1500, 1875, 2170, 2625]
    assert attacks(b) == [0, 375, 730, 1125, 1500, 1875, 2230, 2625]
    a, b = render("fl-chopper")
    assert attacks(a) == list(range(0, 3000, 750))
    assert attacks(b) == list(range(0, 3000, 375))
    a, b = render("fl-articulate")
    for ms in range(0, 3000, 750):
        assert frequency(a, ms) == frequency(b, ms)
        assert peak(a, ms+400, ms+700) == 0
        assert peak(b, ms+400, ms+700) > .4


def test_pitch_direction_and_register() -> None:
    a, b = render("fl-strum")
    for start in [0, 1500]:
        assert frequency(a, start, 80) == 262
        assert frequency(b, start, 80) == 392
    a, b = render("fl-arp")
    melody = [frequency(a, ms) for ms in range(0, 3000, 500)]
    assert melody == [262, 330, 392, 523, 659, 784]
    assert [frequency(b, ms) for ms in range(0, 3000, 500)] == melody[::-1]
    a, b = render("fl-flip")
    assert [frequency(a, ms) for ms in range(0, 3000, 750)] == [262, 330, 392, 392]
    assert [frequency(b, ms) for ms in range(0, 3000, 750)] == [392, 392, 330, 262]
    a, b = render("fl-pr-limit")
    np.testing.assert_array_equal(a[:RATE*3//2], b[:RATE*3//2])
    for ms in range(1500, 3000, 375):
        assert abs(frequency(a, ms)-2*frequency(b, ms)) <= 1


def test_dynamics_and_grace_hit_spacing() -> None:
    for sid, ratio in [("fl-velocity", .32), ("fl-levels", 1.5)]:
        a, b = render(sid)
        for i in range(8):
            ms = i*375
            relative = peak(b, ms, ms+270) / peak(a, ms, ms+270)
            assert relative == pytest.approx(ratio if i%2 else 1., rel=1e-5)
    a, b = render("fl-flam")
    for ms in range(125, 3000, 750):
        for x, gap in [(a, 20), (b, 70)]:
            assert peak(x, ms-100, ms-gap) == 0
            assert peak(x, ms-gap, ms-gap+10) > .07
            assert peak(x, ms, ms+20) > .24


def test_kick_and_bass() -> None:
    a, b = render("fl-sampler")
    assert peak(a, 680, 730) > 100 * peak(b, 680, 730)
    a, b = render("fl-piano")
    assert peak(a, 480, 510) < .001 and peak(b, 480, 510) > .1
    np.testing.assert_array_equal(segment(a, 540, 750), segment(b, 540, 750))
    a, b = render("fl-mixer")
    assert frequency(a, 200) == frequency(b, 200) == 110
    ratio = np.linalg.norm(segment(b, 230, 440)) / np.linalg.norm(segment(a, 230, 440))
    assert 20*np.log10(ratio) == pytest.approx(-3., abs=.02)
    np.testing.assert_array_equal(segment(a, 460, 750), segment(b, 460, 750))
