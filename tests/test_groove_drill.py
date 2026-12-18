from io import BytesIO
from zipfile import ZipFile

import numpy as np
import pytest
import soundfile as sf

from coach.beat_lab import RATE, Pattern, eight_bars
from coach.groove_drill import drill
from coach.groove_review import audition, review, target


def samples(data: bytes) -> np.ndarray:
    x, rate = sf.read(BytesIO(data))
    assert rate == RATE
    return x


@pytest.mark.parametrize("tempo,speed", [(60, 75), (97, 100), (101, 75), (160, 100)])
def test_drill_keeps_click_and_backing(tempo: int, speed: int) -> None:
    pattern = Pattern(tempo, 65, 40, ((1, 5, 9), (5,), (2,), (1, 16)))
    ref = target(pattern, True, (8, 16))
    lesson = drill(ref, 8, 3, speed)
    length = ref.duration/8*100/speed
    assert lesson.bpm == tempo*speed/100
    assert lesson.bar_seconds == pytest.approx(length)
    with ZipFile(BytesIO(lesson.package)) as z:
        assert z.read("Mau.wav") == lesson.guide
        assert z.read("Tap.wav") == lesson.practice
        assert "ô 8 · Bass" in z.read("Huong-dan.txt").decode("utf-8-sig")
        click, backing, lead = [samples(z.read(k+".wav")) for k in ("Click", "Dem", "Be-mau")]
    model, practice = samples(lesson.guide), samples(lesson.practice)
    assert len(model) == len(practice) == round(5*length*RATE)
    assert np.max(abs(model)) < .81
    np.testing.assert_allclose(model, click+backing+lead, atol=3/32768)
    for beat in range(20):
        onset = round(beat*length*RATE/4)
        assert abs(click[onset+1]) > .01
    for cycle in range(5):
        section = slice(round(cycle*length*RATE), round((cycle+1)*length*RATE))
        if cycle in (2, 4):
            assert np.max(abs(lead[section])) > .05
            np.testing.assert_allclose(practice[section], (click+backing)[section], atol=2/32768)
        else:
            np.testing.assert_array_equal(model[section], practice[section])
        if not cycle:
            assert not lead[section].any() and not backing[section].any()


def test_stretched_onset_and_deterministic_pack() -> None:
    pattern = Pattern(120, 50, 30, ((), (), (), (1,)))
    ref = target(pattern, True)
    result = drill(ref, 1, 3, 75)
    assert result.package == drill(ref, 1, 3, 75).package
    with ZipFile(BytesIO(result.package)) as archive:
        lead = samples(archive.read("Be-mau.wav"))
    assert np.flatnonzero(lead)[0] == round((2+.030)*RATE/.75)+1


@pytest.mark.parametrize("bar,lane,speed", [(2, 3, 75), (1, 4, 100), (1, 3, 50), (1, 0, 75)])
def test_reject_empty_or_invalid_drill(bar: int, lane: int, speed: int) -> None:
    with pytest.raises(ValueError):
        drill(target(Pattern(steps=((), (), (), (1,))), True), bar, lane, speed)


def test_two_performances_audition_same_position() -> None:
    pattern = Pattern()
    ref = target(pattern, True, (5, 7))
    exercise = eight_bars(pattern, 5, 7)
    with ZipFile(BytesIO(exercise.package)) as archive:
        first, second = [review(ref, archive.read(k+".mid")) for k in "AB"]
    _, a, b = audition(second, exercise.after, 3, first)
    # Exclude the previous bass tail at the beginning of the audition.
    start = round(.5*RATE)
    assert np.flatnonzero(samples(b)[start:])[0]-np.flatnonzero(samples(a)[start:])[0] == round(.03*RATE)
    _, kick_a, kick_b = audition(second, exercise.after, 0, first)
    assert kick_a == kick_b
