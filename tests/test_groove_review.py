import csv
from io import BytesIO, StringIO
from zipfile import ZipFile

import mido
import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.beat_lab import NOTES, RATE, Pattern, eight_bars, midi
from coach.groove_review import audition, changes, common_errors, review, target


def recording(*notes: tuple[int, int], velocity: int = 90) -> bytes:
    # At 120 BPM with 500 PPQ one tick is exactly one millisecond.
    song = mido.MidiFile(type=0, ticks_per_beat=500)
    track = song.add_track()
    previous = 0
    for ms, pitch in notes:
        track.append(mido.Message("note_on", time=ms-previous, velocity=velocity, note=pitch))
        track.append(mido.Message("note_on", velocity=0, note=pitch))
        previous = ms
    buf = BytesIO()
    song.save(file=buf)
    return buf.getvalue()


@pytest.mark.parametrize("bpm", [60, 97, 120, 160])
@pytest.mark.parametrize("variant", [False, True])
def test_exact_round_trip(bpm: int, variant: bool) -> None:
    pattern = Pattern(bpm, 65, 40, (tuple(range(1, 17)), (5,), (2,), (2, 3, 16)), 2)
    take = review(target(pattern, variant), midi(pattern, variant))
    assert take.paired == 21
    assert take.missing == take.extra == take.ignored == 0
    assert all(r.ms == 0 for r in take.rows)
    _, left, right = audition(take, .7)
    assert left == right


def test_only_one_timing_change_in_eight_bars() -> None:
    pattern = Pattern(steps=((1, 5, 9, 13), (5, 13), tuple(range(1, 17)), (7, 9, 15)))
    ref = target(pattern, True, (5, 7))
    with ZipFile(BytesIO(eight_bars(pattern, 5, 7).package)) as z:
        first, second = [review(ref, z.read(k+".mid")) for k in "AB"]
    assert common_errors(first, second) == (200, 0., 0.)
    (note, a, b), = changes(first, second)
    assert (note.lane, note.bar, note.step, a, b) == (3, 5, 7, -30., 0.)
    assert note.time == pytest.approx(8.78)
    start, left, right = audition(first, note.time, 3)
    assert start == pytest.approx(8.13)
    x, y = [sf.read(BytesIO(w))[0] for w in (left, right)]
    assert np.flatnonzero(x)[0]-np.flatnonzero(y)[0] == round(.03*RATE)
    assert len(x) == len(y) == round(1.5*RATE)
    rows = list(csv.DictReader(StringIO(first.csv().decode("utf-8-sig"))))
    assert len(rows) == 200 and sum(r["status"] == "Sớm" for r in rows) == 1
    assert next(r for r in rows if r["status"] == "Sớm")["offset_ms"] == "-30.0"


def test_ambiguous_high_swing_prefers_maximum_coverage() -> None:
    # Goals at 161.875 and 187.5 ms. First event is nearer the second goal.
    ref = target(Pattern(160, 65, 40, ((), (), (), (2, 3)), 2), True)
    result = review(ref, recording((181, 33), (213, 33)))
    assert [r.ms for r in result.rows] == pytest.approx([19.125, 25.5])
    single = review(ref, recording((181, 33)))
    assert [r.ms for r in single.rows] == [None, -6.5]


def test_missing_duplicate_other_pitch_and_recovery() -> None:
    ref = target(Pattern(steps=((1, 5, 9), (), (), ())), False)
    a = review(ref, recording((3, 36), (4, 36), (7, 60), (980, 36)))
    b = review(ref, recording((0, 36), (504, 36)))
    assert (a.missing, a.extra, a.ignored) == (1, 1, 1)
    assert [r.status for r in a.rows] == ["Muộn", "Thừa", "Thiếu", "Sớm"]
    assert common_errors(a, b) == (1, 3., 0.)
    assert [(x.step, prev, curr) for x, prev, curr in changes(a, b)] == [
        (1, 3., 0.), (5, None, 4.), (9, -20., None)]
    assert common_errors(b, review(ref, recording((1000, 36)))) is None
    with pytest.raises(ValueError):
        common_errors(a, review(target(ref.pattern, True), recording((3, 36))))


def test_custom_mapping_and_velocity_isolated() -> None:
    ref = target(Pattern(steps=((1,), (), (), ())), False)
    take = review(ref, recording((0, 60), velocity=12), (60, 39, 42, 33))
    assert take.rows[0].played.velocity == 12
    start, left, right = audition(take, 0)
    assert not start and left == right
    assert ",Kick,60," in take.csv().decode()
    with pytest.raises(ValueError):
        audition(take, float("nan"))


@pytest.mark.parametrize("payload,mapping", [
    (b"bad", NOTES), (bytes(512*1024+1), NOTES), (recording((0, 67)), NOTES),
    (recording((3000, 36)), NOTES), (recording(*[(0, 36)]*1025), NOTES),
    (recording((0, 36)), (36, 36, 42, 33)), (recording((0, 36)), (36, 39, -1, 33)),
], ids=["bad", "large", "no_lane", "long", "dense", "duplicate", "invalid"])
def test_invalid_input(payload: bytes, mapping: tuple[int, ...]) -> None:
    with pytest.raises(ValueError):
        review(target(Pattern(), False), payload, mapping)


def test_review_mode_switch() -> None:
    app = AppTest.from_string("from coach.beat_lab_ui import beat_panel\nbeat_panel()", default_timeout=20).run()
    app.checkbox[0].check().run()
    app.checkbox[-1].check().run()
    assert not app.exception and any("Mẫu B · 1 ô" in c.value for c in app.caption)
    app.radio[-1].set_value("A").run()
    assert any("Mẫu A · 1 ô" in c.value for c in app.caption)
    app.checkbox[1].check().run()
    app.checkbox[-1].check().run()
    assert not app.exception and any("Mẫu B · 8 ô" in c.value for c in app.caption)
