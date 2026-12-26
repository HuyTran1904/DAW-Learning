"""Check frequency, partial strength and time independently of guide labels."""
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from coach.fl_vocal_listening import CUES
from coach.mix_examples import RATE, render

Signal = NDArray[np.float32]


def at(x: Signal, start: float, end: float, hz: float) -> float:
    region = x[round(start*RATE):round(end*RATE)]
    phase = np.arange(len(region)) * 2*np.pi*hz / RATE
    return float(abs(np.mean(np.hanning(len(region))*region*np.exp(-1j*phase))))


def test_mistuned_middle_contains_two_close_frequencies() -> None:
    a, b = render("fl-tune-note")
    np.testing.assert_array_equal(a[:RATE], b[:RATE])
    f = 220 * 2**(-30/1200)
    assert at(a, 1.03, 1.87, f) > .015
    assert at(a, 1.03, 1.87, 220) > .015
    assert at(b, 1.03, 1.87, f) < .004
    assert at(b, 1.03, 1.87, 220) > .033


def test_vowel_keeps_fundamental_and_changes_spectral_peaks() -> None:
    a, b = render("fl-tune-vowel")
    for signal in (a, b):
        assert at(signal, .2, 2.8, 180) > .015
    assert at(a, .2, 2.8, 720) > at(b, .2, 2.8, 720)*2
    assert at(b, .2, 2.8, 900) > at(a, .2, 2.8, 900)*2


def test_split_and_shortening_affect_only_one_part() -> None:
    a, b = render("fl-tune-slice")
    np.testing.assert_array_equal(a[:RATE*3//2], b[:RATE*3//2])
    assert at(a, 1.6, 2.9, 196) > .02
    assert at(b, 1.6, 2.9, 220) > .02
    a, b = render("fl-tune-edge")
    assert a[round(1.15*RATE):round(1.4*RATE)].any()
    assert not b[round(1.15*RATE):round(1.5*RATE)].any()
    assert at(a, 1.6, 2.9, 247) == pytest.approx(at(b, 1.6, 2.9, 247), abs=.001)


def test_passing_note_and_upper_voice() -> None:
    a, b = render("fl-tune-scale")
    assert at(a, 1.1, 1.8, 247) > .017 and at(b, 1.1, 1.8, 233) > .017
    a, b = render("fl-tune-harmony")
    for i, (low, high) in enumerate(((220, 277), (247, 294), (277, 330))):
        assert at(b, i+.05, i+.85, low) == pytest.approx(at(a, i+.05, i+.85, low), abs=.001)
        assert at(b, i+.05, i+.85, high) > .008
        assert at(a, i+.05, i+.85, high) < .001


def test_glide_and_bend_are_audible_in_local_spectra() -> None:
    a, b = render("fl-tune-join")
    assert at(a, 1.32, 1.42, 196) > 2*at(b, 1.32, 1.42, 196)
    a, b = render("fl-tune-pass")
    assert at(a, 1.27, 1.63, 247) > 2*at(b, 1.27, 1.63, 247)
    assert at(b, 1.27, 1.63, 252) > .014


def test_only_requested_demo_has_pitch_guides(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    for sid in CUES:
        demo = coach(Question(question="Nghe ví dụ A/B", previous="ref-" + sid), root=tmp_path)
        assert demo.demo_seconds == 3 and not demo.observations and not demo.listen_window
        assert len(demo.clips) == 2
        for clip, wav in zip(demo.clips, render(sid), strict=True):
            assert clip.pitches
            for lane in clip.pitches:
                assert len(lane) == 300
                assert all(hz == 0 or 150 <= hz <= 340 for hz in lane)
            for i in range(300):
                if all(lane[i] == 0 for lane in clip.pitches):
                    assert not wav[i*RATE//100:(i+1)*RATE//100].any()
