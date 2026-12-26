"""Check the audible differences against time and pitch, without using the labels."""
import numpy as np
from numpy.typing import NDArray
import pytest

from coach.arrangement_listening import CUES
from coach.mix_examples import RATE, preview, render

Signal = NDArray[np.float32]


def band(audio: Signal, start: float, hz: float, seconds: float = .16) -> float:
    section = audio[round(start*RATE):round((start+seconds)*RATE)]
    window = np.hanning(len(section))
    basis = np.exp(-2j*np.pi*hz*np.arange(len(section))/RATE)
    return float(abs(np.sum(section * window * basis)) / window.sum())


@pytest.mark.parametrize("sid", CUES)
def test_arrangement_clock_and_guide(sid: str) -> None:
    pair, maps = preview(sid)
    assert not np.array_equal(*pair)
    for signal, guide in zip(pair, maps, strict=True):
        assert len(signal) == 8 * RATE
        assert guide is not None
        levels = np.array(guide)
        assert levels.shape == (3, 64)
        assert levels.min() >= 0 and levels.max() == 100
        assert np.all(levels.max(axis=1) == 100)
        silent = levels.max(axis=0) == 0
        assert np.array_equal(silent, np.max(np.abs(signal.reshape(64, -1)), axis=1) == 0)


def test_entry_bar_and_drum_break() -> None:
    a, b = render("fl-split-layers")
    for i in range(8):
        assert band(a, i*.5+.12, 110) > .025
        assert band(b, i*.5+.12, 110) < .001
    np.testing.assert_array_equal(a[4*RATE:], b[4*RATE:])
    (a, b), (_, guide) = preview("fl-mute-clip")
    assert guide is not None
    assert not any(guide[0][32:48]) and all(any(row[32:48]) for row in guide[1:])
    np.testing.assert_array_equal(a[:4*RATE], b[:4*RATE])
    np.testing.assert_array_equal(a[6*RATE:], b[6*RATE:])
    for i in range(4):
        assert band(a, 4+i*.5, 2200, .04) > .005
        assert band(b, 4+i*.5, 2200, .04) < .0001
    a, b = render("fl-slice-fill")
    assert np.max(np.abs(a[int(5.5*RATE):6*RATE])) > .1
    assert not np.any(b[int(5.5*RATE):6*RATE])
    np.testing.assert_array_equal(a[6*RATE:], b[6*RATE:])


def test_order_and_repeat_target() -> None:
    a, b = render("fl-arrange-clone")
    np.testing.assert_array_equal(a[2*RATE:4*RATE], b[6*RATE:])
    np.testing.assert_array_equal(b[2*RATE:4*RATE], a[6*RATE:])
    assert band(a, 2.05, 659) > 20*band(b, 2.05, 659)
    a, b = render("fl-loop-return")
    np.testing.assert_array_equal(a[:6*RATE], b[:6*RATE])
    np.testing.assert_array_equal(a[6*RATE:], a[:2*RATE])
    np.testing.assert_array_equal(b[6*RATE:], b[2*RATE:4*RATE])


def test_clip_stretch_and_automation() -> None:
    a, b = render("fl-stretch-clip")
    for i, hz in enumerate((262, 330, 392, 440)):
        assert band(a, 2.07+i*.5, hz) > .025
        assert band(b, 2.07+i, hz) > .025
    assert band(a, 5.07, 440) < .001
    a, b = render("fl-hold")
    assert band(a, 3.6, 440) > 4*band(b, 3.6, 440)
    np.testing.assert_array_equal(a[4*RATE:], b[4*RATE:])
    a, b = render("fl-crossfade")
    for x in (3.84, 4.08):
        assert min(band(b, x, hz, .08) for hz in (110, 330)) > .018
        assert min(band(a, x, hz, .08) for hz in (110, 330)) < .001
