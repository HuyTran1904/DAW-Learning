import csv
from io import BytesIO, StringIO
from zipfile import ZipFile

import mido
import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.cadence_lab import KEYS, RATE, Check, Lesson, compare, listen, midi, movement, package
from coach.lesson_search import lesson_matches


@pytest.mark.parametrize("key", KEYS)
def test_spelling_transposition_and_resolution(key: str) -> None:
    lesson = Lesson(key)
    a, b = lesson.chords(False), lesson.chords(True)
    assert [movement(x) for x in (a, b)] == [35, 11]
    assert b[2][1]-b[1][1] == -1 and b[2][2]-b[1][2] == 1
    extended = Lesson(key, ninths=True)
    assert extended.chords(False) == b
    for i, pitch_classes in enumerate(({2, 5, 9, 0}, {7, 11, 2, 5}, {0, 4, 7})):
        for phrase in (a, b):
            chord = phrase[i]
            assert sorted(chord) == list(chord)
            assert {(n-KEYS.index(key))%12 for n in chord} == pitch_classes
        added = extended.chords(True)[i]
        assert added[:-1] == b[i] and (added[-1]-added[0])%12 == 2
        assert lesson.note(added[0])[:-1] == lesson.names(False)[i].removesuffix("m7").removesuffix("7")
    if key == "F♯":
        assert lesson.note(b[1][2]) == "E♯4"


@pytest.mark.parametrize("bpm", [60, 97, 150])
@pytest.mark.parametrize("ninths", [False, True])
def test_midi_round_trip_and_audio(bpm: int, ninths: bool) -> None:
    lesson = Lesson("B♭", bpm, ninths)
    with ZipFile(BytesIO(package(lesson))) as z:
        rows = list(csv.DictReader(StringIO(z.read("notes.csv").decode("utf-8-sig"))))
        assert len(rows) == (27 if ninths else 24)
        power = []
        for name in "AB":
            data = z.read(name+".mid")
            song = mido.MidiFile(file=BytesIO(data))
            assert song.length == pytest.approx(lesson.bar*3)
            checks = compare(lesson, data, name == "B")
            assert len(checks) == 3
            assert all(r.actual == r.goal and r.spread_ms == 0 for r in checks)
            clip, rate = sf.read(BytesIO(z.read(name+".wav")))
            assert rate == RATE and len(clip) == round(3*lesson.bar*RATE)
            power.append(np.mean(clip**2))
            assert max(abs(clip)) < .8
            for i, check in enumerate(checks):
                start = round(i*lesson.bar*RATE)
                x = clip[start:start+RATE]
                spec = abs(np.fft.rfft(x*np.hanning(len(x))))
                peaks = np.flatnonzero((spec[1:-1] > spec[2:]) & (spec[1:-1] > spec[:-2]) &
                                       (spec[1:-1] > .3*spec.max()))+1
                assert tuple(np.rint(69+12*np.log2(peaks/440))) == check.goal
                assert not clip[round((i+.9)*lesson.bar*RATE):round((i+1)*lesson.bar*RATE)].any()
        assert power[0] == pytest.approx(power[1], rel=.001)


def test_solo_ninth_and_missing_bar() -> None:
    lesson = Lesson(ninths=True)
    a, b = listen(lesson, lesson.chords(False), lesson.chords(True), 4)
    assert not sf.read(BytesIO(a))[0].any() and sf.read(BytesIO(b))[0].any()
    assert package(lesson) == package(lesson)
    checks = compare(lesson, midi(lesson, False), True)
    assert [r.missing for r in checks] == [(64,), (69,), (74,)]
    assert all(not r.added for r in checks)
    assert Check((36, 52, 55, 60), (48, 52, 55), 0.).status.startswith("Cùng lớp")
    assert Check((36,), (), None).status == "Thiếu hợp âm"


def test_input_limits_and_jitter() -> None:
    def make(times: list[int]) -> bytes:
        song = mido.MidiFile(type=0, ticks_per_beat=500)
        track = song.add_track()
        for delta in times:
            track.append(mido.Message("note_on", note=60, velocity=100, time=delta))
        buf = BytesIO()
        song.save(file=buf)
        return buf.getvalue()
    lesson = Lesson(bpm=120)
    first, second, third = compare(lesson, make([0, 150, 1700, 300]), False)
    assert first.spread_ms == 150 and second.spread_ms == 300
    assert third.actual == () and second.actual == (60, 60)
    for data in (make([151]), make([6000]), make([0]*13), make([0]*37), b"invalid"):
        with pytest.raises(ValueError):
            compare(lesson, data, False)


def test_discovery_and_controls() -> None:
    assert lesson_matches("vong ii v i")[0] == "sevenths"
    app = AppTest.from_string("from coach.cadence_ui import cadence_panel\ncadence_panel()", default_timeout=20).run()
    app.checkbox[0].check().run()
    app.radio[0].set_value("Thêm bậc chín").run()
    app.radio[1].set_value("Bậc chín").run()
    assert app.info and not app.exception
    app.checkbox[1].check().run()
    app.radio[0].set_value("Dẫn bè").run()
    assert not app.exception and not app.info
