"""Verify timing with sample windows and known pitches, separately from the UI map."""
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from coach.fl_rhythm_listening import CUES
from coach.mix_examples import RATE, render

Signal = NDArray[np.float32]


def ms(value: float) -> int:
    return round(value * RATE / 1000)


def tone(x: Signal, start: float, end: float, frequency: int) -> float:
    segment = x[ms(start):ms(end)]
    phase = np.arange(segment.size) * 2 * np.pi * frequency / RATE
    return float(abs(np.mean(segment * np.exp(1j * phase))))


@pytest.mark.parametrize(("sid", "changed"), [
    ("fl-step-shift", [1]), ("fl-track-shift", [0, 1, 2, 3]),
    ("fl-audio-warp", [1]), ("fl-audio-shift", [1, 3]), ("fl-quant-zone", [0, 2]),
])
def test_only_intended_beats_change(sid: str, changed: list[int]) -> None:
    a, b = render(sid)
    beats = ((a-b).reshape(4, -1) != 0).any(axis=1)
    assert np.flatnonzero(beats).tolist() == changed
    for i in changed:
        start = i*750
        plain, late = (b, a) if sid in {"fl-audio-warp", "fl-quant-zone"} else (a, b)
        assert tone(plain, start+5, start+40, 540) > .035
        assert tone(late, start+5, start+40, 540) < .012
        delay = {"fl-audio-warp": 120, "fl-audio-shift": 90, "fl-quant-zone": 45}.get(sid, 75)
        assert tone(late, start+delay+5, start+delay+40, 540) > .035


def test_roll_onsets_between_clicks_and_last_variation() -> None:
    a, b = render("fl-step-roll")
    def onsets(x: Signal) -> list[int]:
        active = np.abs(x[ms(500):ms(750)]).reshape(-1, ms(.5)).max(axis=1) > 1e-6
        return np.flatnonzero(active & ~np.roll(active, 1)).tolist()
    assert onsets(a) == [125]
    assert onsets(b) == [125, 250, 375]
    a, b = render("fl-step-burn")
    np.testing.assert_array_equal(a[:ms(2625)], b[:ms(2625)])
    assert a[ms(2625):].any() and not b[ms(2625):].any()


def test_note_off_changes_leave_short_notes_and_timing_alone() -> None:
    a, b = render("fl-gate-time")
    assert a[ms(260):ms(600)].any() and not b[ms(260):ms(600)].any()
    np.testing.assert_array_equal(a[ms(750):ms(1500)], b[ms(750):ms(1500)])
    a, b = render("fl-quant-tail")
    assert not a[ms(500):ms(650)].any() and b[ms(500):ms(650)].any()
    a, b = render("fl-hat-choke")
    np.testing.assert_array_equal(a[:ms(370)], b[:ms(370)])
    assert a[ms(450):ms(740)].any() and not b[ms(450):ms(740)].any()
    a, b = render("fl-swing-trim")
    assert tone(a, 760, 840, 494) > .03
    assert tone(b, 760, 840, 494) < .01


def test_rate_pitch_and_level_are_independent() -> None:
    a, b = render("fl-arp-rate")
    assert not a[ms(190):ms(320)].any() and tone(b, 190, 320, 330) > .05
    for sid in ("fl-pad-dynamics", "fl-pad-cycle"):
        a, b = render(sid)
        np.testing.assert_array_equal(a[:ms(375)], b[:ms(375)])
        assert tone(a, 380, 505, 375) > .05 and tone(b, 380, 505, 515) > .05
        ratio = tone(a, 5, 130, 375) / tone(a, 380, 505, 375)
        assert ratio == pytest.approx(.28/.65 if sid == "fl-pad-dynamics" else 1, abs=.03)


def test_pickup_and_template_direction() -> None:
    a, b = render("fl-audio-downbeat")
    assert not a[ms(500):ms(600)].any() and tone(b, 505, 580, 880) > .03
    assert tone(b, 760, 855, 330) > .05
    a, b = render("fl-audio-groove")
    assert np.flatnonzero(b[ms(250):ms(600)])[0] == ms(190)+1
    assert np.flatnonzero(b[ms(1000):ms(1300)])[0] == ms(90)+1
    assert np.flatnonzero(a[ms(250):ms(600)])[0] == ms(125)+1


def test_api_timing_maps_cover_real_audio_and_do_not_claim_measurements(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    for sid in CUES:
        answer = coach(Question(question="Nghe ví dụ A/B", previous="ref-" + sid), root=tmp_path)
        assert not answer.observations and not answer.listen_window
        for wav, clip in zip(render(sid), answer.clips, strict=True):
            assert clip.rhythm and clip.rhythm.bpm == 80
            mask = np.zeros(len(wav), dtype=bool)
            for beat in range(4):
                mask[ms(750*beat):ms(750*beat+115)] = True
            for hit in clip.rhythm.hits:
                start = ms(hit.start_ms)
                stop = start + ms(hit.duration_ms)
                assert 0 <= start < stop <= len(wav)
                mask[start:stop] = True
                assert np.std(wav[start:stop]) > .005
            assert not wav[~mask].any()


def test_jersey_spacing_and_last_beat_triplets_in_the_waveform() -> None:
    a, b = render("fl-style-jersey")
    for signal, expected in ((a, [0, 4, 6]), (b, [0, 3, 6])):
        assert [i for i in range(8)
                if tone(signal, i*375, i*375+120, 260) > .04] == expected
    a, b = render("fl-style-atl-trio")
    np.testing.assert_array_equal(a[:ms(2250)], b[:ms(2250)])
    assert not a[ms(2500):ms(2560)].any() and b[ms(2500):ms(2560)].any()
    assert not b[ms(2625):ms(2685)].any() and a[ms(2625):ms(2685)].any()
