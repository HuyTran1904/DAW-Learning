"""Check audible differences in the delivered signals, independently of the labels."""
import numpy as np
from numpy.typing import NDArray

from coach.mix_examples import RATE, render

Signal = NDArray[np.float32]


def magnitude(x: Signal, hz: int) -> float:
    return float(abs(np.fft.rfft(x * np.hanning(len(x)))[round(hz * len(x) / RATE)]))


def test_stereo_swap_and_merged_left_keep_both_notes() -> None:
    a, b = render("fl-swap")
    np.testing.assert_array_equal(a[:, ::-1], b)
    assert not a[:RATE//2, 1].any() and not a[RATE:3*RATE//2, 0].any()
    a, b = render("fl-pan")
    assert not b[:, 1].any()
    np.testing.assert_allclose(b[:, 0], a.mean(axis=1), atol=1e-7)
    for hz in (330, 740):
        assert magnitude(b[:, 0], hz) > 100


def test_four_ping_pong_repeats_preserve_energy() -> None:
    a, b = render("fl-ping")
    np.testing.assert_array_equal(a[:RATE//2], b[:RATE//2])
    for i in range(1, 5):
        part = slice(i*RATE//2, (i+1)*RATE//2)
        assert not b[part, i % 2].any() and b[part, 1-i % 2].any()
        np.testing.assert_allclose(np.sum(b[part]**2), np.sum(a[part]**2), rtol=1e-6)


def test_echo_feedback_reduces_highs_on_each_pass() -> None:
    a, b = render("fl-echo-filter")
    np.testing.assert_array_equal(a[:RATE//2], b[:RATE//2])
    for i in range(1, 5):
        part = slice(i*RATE//2, (i+1)*RATE//2)
        assert abs(magnitude(b[part], 440) / magnitude(a[part], 440) - 1) < .01
        assert abs(magnitude(b[part], 3520) / magnitude(a[part], 3520) - .45**i) < .005


def test_room_preserves_direct_and_changes_only_the_tail() -> None:
    a, b = render("fl-room-width")
    np.testing.assert_array_equal(a[:15*RATE//1000], b[:15*RATE//1000])
    np.testing.assert_allclose(b.mean(axis=1), a[:, 0], atol=1e-7)
    assert np.std(b[:, 0] - b[:, 1]) > .01
    early, late = render("fl-room-delay")
    assert np.flatnonzero(early != late)[0] == 15*RATE//1000+1
    assert not late[8*RATE//100:RATE//10].any()
    np.testing.assert_array_equal(early[RATE//10:RATE], late[185*RATE//1000:1085*RATE//1000])
    a, b = render("fl-room-low")
    np.testing.assert_array_equal(a[:15*RATE//1000], b[:15*RATE//1000])
    tail = slice(RATE//10, RATE)
    assert magnitude(b[tail], 132) < .05*magnitude(a[tail], 132)


def test_polarity_and_sidechain_have_distinct_low_frequency_effects() -> None:
    a, b = render("fl-polarity")
    assert magnitude(b, 110) < .001*magnitude(a, 110)
    np.testing.assert_allclose(magnitude(b, 1320), magnitude(a, 1320), rtol=.001)
    a, b = render("fl-duck")
    for start in range(0, len(a), 3*RATE//4):
        assert np.std((a-b)[start:start+RATE//16]) > .08
        np.testing.assert_array_equal(a[start+RATE//2:start+3*RATE//4],
                                      b[start+RATE//2:start+3*RATE//4])


def test_soft_knee_changes_notes_near_threshold() -> None:
    hard, soft = render("fl-knee")
    change = np.max(abs(hard-soft).reshape(2, 6, -1), axis=2)
    assert (change[:, [0, 5]] == 0).all()
    assert (change[:, [2, 3]] > change[:, [1, 4]]).all()


def test_eq_solo_slope_and_bandwidth() -> None:
    a, b = render("fl-solo-band")
    for hz in (110, 2640):
        assert magnitude(b, hz) < .01*magnitude(a, hz)
    assert magnitude(b, 660) > .95*magnitude(a, 660)
    a, b = render("fl-eq-slope")
    assert .2 < magnitude(b, 110) / magnitude(a, 110) < .3
    np.testing.assert_allclose(magnitude(a, 1320), magnitude(b, 1320), rtol=.01)
    a, b = render("fl-eq-width")
    for hz in (392, 494):
        assert magnitude(b, hz) < .6*magnitude(a, hz)
    np.testing.assert_allclose(magnitude(a, 440), magnitude(b, 440), rtol=.05)


def test_bass_motion_and_gap_texture() -> None:
    a, b = render("fl-style-dnb")
    mid = slice(RATE*5//4, RATE*7//4)
    assert abs(magnitude(b[mid], 110)/magnitude(a[mid], 110)-1) < .01
    assert magnitude(b[mid], 1100) < .08*magnitude(a[mid], 1100)
    assert magnitude(b[:RATE//2], 1100) > .85*magnitude(a[:RATE//2], 1100)
    a, b = render("fl-style-future-air")
    for i, (x, y) in enumerate(zip(np.split(a, 8), np.split(b, 8), strict=True)):
        if i % 2:
            assert np.std(x) < .001 and np.std(y) > .01
        else:
            np.testing.assert_array_equal(x, y)
