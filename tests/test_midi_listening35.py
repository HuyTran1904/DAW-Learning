"""Measure the WAV cues directly, without reading the score or clip descriptions."""
import numpy as np
from numpy.typing import NDArray
import pytest
from scipy.signal import find_peaks

from coach.mix_examples import RATE, render

Signal = NDArray[np.float32]


def events(signal: Signal) -> tuple[list[int], list[int]]:
    """Detect the two zero-valued fade endpoints between adjacent notes.

    A pitched tone can cross zero for one sample. Recover the boundaries
    before converting to ms so changes in pitch or gain cannot shift them.
    """
    nonzero = np.flatnonzero(abs(signal) > 1e-9)
    groups = np.split(nonzero, np.flatnonzero(np.diff(nonzero) >= 3) + 1)
    starts = [round(int(g[0]) * 1000 / RATE) for g in groups]
    ends = [round((int(g[-1]) + 1) * 1000 / RATE) for g in groups]
    return starts, ends


def pitches(signal: Signal, ms: int, duration: int = 120) -> list[int]:
    part = signal[ms * RATE // 1000:(ms + duration) * RATE // 1000]
    spectrum = np.abs(np.fft.rfft(part * np.hanning(len(part)), n=RATE))
    return list(find_peaks(spectrum, height=.45 * spectrum.max(), distance=15)[0])


@pytest.mark.parametrize("tool", ["arp", "span", "quantize"])
def test_duration_keeps_the_attack(tool: str) -> None:
    a, b = render("live-midi-" + tool)
    start, end = events(a)
    new_start, new_end = events(b)
    assert len(start) == len(new_start) == 8
    assert new_start == pytest.approx(start, abs=2)
    if tool == "quantize":
        assert new_end == pytest.approx([250 + i * 375 for i in range(8)], abs=3)
        assert all(abs(x - y) >= 25 for x, y in zip(end, new_end, strict=True))
    else:
        assert np.mean(np.subtract(end, start)) > 1.8 * np.mean(np.subtract(new_end, new_start))
        assert pitches(a, 12, 90) == pitches(b, 12, 90)


def test_flam_and_groove_cues() -> None:
    a, b = render("live-midi-ornament")
    plain = events(a)[0]
    decorated = events(b)[0]
    assert len(plain) == 4 and decorated[1::2] == pytest.approx(plain, abs=2)
    assert np.subtract(plain, decorated[::2]) == pytest.approx([45]*4, abs=2)
    a, b = render("live-midi-warp")
    even, fast = events(a)[0], events(b)[0]
    assert len(even) == len(fast) == 8
    assert [fast[0], fast[-1]] == pytest.approx([even[0], even[-1]], abs=2)
    assert np.ptp(np.diff(even)) < 3 and np.all(np.diff(fast, n=2) < 0)
    a, b = render("live-midi-rhythm")
    assert events(a)[0] == pytest.approx([0, 1125, 2250], abs=2)
    assert events(b)[0] == pytest.approx([0, 375, 1125, 1875, 2250], abs=2)


def test_accent_phase_and_strum_spacing() -> None:
    a, b = render("live-midi-shaper")
    assert events(a) == events(b)
    for signal, strong in ((a, [0, 4]), (b, [1, 5])):
        peaks = np.max(abs(signal.reshape(8, -1)), axis=1)
        assert list(np.flatnonzero(peaks > .8 * peaks.max())) == strong
    a, b = render("live-midi-strum")
    assert events(a)[0][:4] == pytest.approx([0, 100, 200, 300], abs=2)
    assert events(b)[0][:4] == pytest.approx([0, 150, 240, 300], abs=2)


def test_contour_vibrato_and_chord_change() -> None:
    a, b = render("live-midi-lfo")
    for t in (75, 325):
        assert pitches(a, t, 100) == [440]
    assert pitches(b, 75, 100)[0] > 446 and pitches(b, 325, 100)[0] < 434
    a, b = render("live-midi-shape")
    assert events(a) == events(b)
    assert [pitches(a, 375*i + 20)[0] for i in range(8)] == [262, 294, 330, 392, 440, 392, 330, 294]
    assert pitches(b, 375 + 20) == [349]
    a, b = render("live-midi-seed")
    assert events(a) == events(b)
    assert max(pitches(a, i*375 + 20)[0] for i in range(8)) > 392
    assert all(261 <= pitches(b, i*375 + 20)[0] <= 392 for i in range(8))
    a, b = render("live-midi-stacks")
    assert pitches(a, 300, 500) == pitches(b, 300, 500) == pitches(a, 1650, 500) == [262, 330, 392, 523]
    assert pitches(b, 1650, 500) == [175, 220, 262, 523]
