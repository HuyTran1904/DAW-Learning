import csv
from io import BytesIO
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.keyboard_practice import compare
from coach.keyboard_touch import touches, touch_csv, touch_example, touch_preview
from coach.lesson_audio import SCORES
from coach.midi_reference import KeyEvent, PedalEvent, midi_performances, midi_voices
from tests.test_midi_reference import song, TEMPO


@pytest.mark.parametrize("kind", SCORES)
def test_cc64_examples_cover_both_bars(kind: str) -> None:
    for bar in SCORES[kind]:
        data = touch_example(bar)
        assert data == touch_example(bar)
        events, = midi_performances(data).values()
        notes, = midi_voices(data).values()
        result = compare(bar, notes, 120, 0.)
        assert result.matched == 4
        rows = touches(events, result)
        assert len(rows) == sum(len(notes) for notes in bar)
        assert all(r.hold_ms == 250 and r.sustain_ms == 125 and r.pedal and not r.issue for r in rows)
        assert [r.velocity for r in rows] == [v for v, chord in zip((100, 60, 80, 60), bar) for _ in chord]
        assert all(r.start == (r.beat-1)/2 for r in rows)


def test_tempo_change_controller_and_channel_isolation() -> None:
    # Pedal before the first note. Velocity zero releases it at tick 480.
    # The tempo halves at tick 480, pedal up follows 480 ticks later.
    events = bytes.fromhex("00 b0 40 40 00 90 45 50 83 60 90 45 00 00 b1 40 00 83 60 b0 40 3f")
    data = song(TEMPO, events)
    voice, = midi_performances(data).values()
    notes, = midi_voices(data).values()
    assert len(notes) == 2 and len(voice) == 4
    result = compare(SCORES["sample_chop"][0], notes, 120, 0.)
    row, = touches(voice, result)
    assert (row.hold_ms, row.sustain_ms, row.velocity) == (500, 1000, 80)


def test_pedal_and_velocity_auditions_are_independent() -> None:
    bar = SCORES["sample_chop"][0]
    data = touch_example(bar)
    events, = midi_performances(data).values()
    result = compare(bar, next(iter(midi_voices(data).values())), 120, 0.)
    rows = touches(events, result)
    dry, wet = [sf.read(BytesIO(x))[0] for x in touch_preview(rows, result, pedal=True)]
    assert len(dry) == len(wet) == 32000
    assert not dry[4000:8000].any() and max(abs(wet[4100:5900])) > .3
    assert not wet[6000:8000].any()
    fixed, played = [sf.read(BytesIO(x))[0] for x in touch_preview(rows, result, pedal=False)]
    assert not played[4000:8000].any()
    assert max(abs(played[:4000])) / max(abs(fixed[:4000])) == pytest.approx(100/80, abs=.001)
    assert max(abs(played[8000:12000])) / max(abs(fixed[8000:12000])) == pytest.approx(60/80, abs=.001)
    assert np.allclose(played, dry)
    exported = list(csv.DictReader(touch_csv(rows).decode("utf-8-sig").splitlines()))
    assert exported[0]["sustain_ms"] == "125.0" and exported[0]["velocity"] == "100"


def test_hold_boundaries_and_ambiguous_voices() -> None:
    keys = [KeyEvent(.8, 60, True, 80), KeyEvent(1., 60, False, 0)]
    result = compare(SCORES["sample_chop"][0], keys, 120, .8)
    no_cc, = touches(keys, result)
    assert no_cc.hold_ms == 200 and no_cc.sustain_ms is None
    off, = touches([PedalEvent(.1, 63), *keys], result)
    assert off.sustain_ms == 0 and not off.pedal
    held, = touches([PedalEvent(.1, 64), *keys, PedalEvent(4., 0)], result)
    assert held.sustain_ms == 3000
    incomplete = touches([PedalEvent(.1, 64), *keys], result)
    assert incomplete[0].end is None
    with pytest.raises(ValueError, match="CC64"):
        touch_preview(incomplete, result, pedal=True)
    for sequence in (keys[:1], [keys[0], keys[0], keys[1], keys[1]]):
        rows = touches(sequence, result)
        assert all(row.hold_ms is None and row.issue for row in rows)
        with pytest.raises(ValueError, match="Note Off"):
            touch_preview(rows, result, pedal=False)


def test_detail_panel_shows_missing_cc_and_recovers() -> None:
    app = AppTest.from_string("""
from coach.keyboard_ui import practice_panel
practice_panel("keyboard_timing")
""", default_timeout=20).run()
    from coach.midi_reference import lesson_midi
    with patch("streamlit.file_uploader", return_value=BytesIO(lesson_midi("keyboard_timing"))):
        app.checkbox[0].check().run()
        app.checkbox[1].check().run()
        app.radio[-1].set_value("Pedal").run()
        assert not app.exception and "CC64" in app.info[0].value
    with patch("streamlit.file_uploader", return_value=BytesIO(touch_example(SCORES["keyboard_timing"][0]))):
        app.run()
        app.checkbox[1].check().run()
        app.radio[-1].set_value("Pedal").run()
        assert not app.exception and app.get("iframe")
        assert list(app.dataframe[-1].value["Ngân thêm (ms)"]) == [125.]*4


@pytest.mark.parametrize("kind", ["piano_velocity", "piano_gate", "piano_pedal"])
def test_lesson_audio_and_controller_values_agree(kind: str) -> None:
    from coach.lesson_audio import lesson_demo
    from coach.midi_reference import lesson_midi

    data = lesson_midi(kind)
    events, = midi_performances(data).values()
    notes, = midi_voices(data).values()
    signal, rate = sf.read(BytesIO(lesson_demo(kind)))
    assert len(signal) == 4.25*rate
    assert not signal[2*rate:round(2.25*rate)].any()
    for index, origin in enumerate((0., 2.25)):
        result = compare(SCORES[kind][index], notes, 120., origin)
        rows = touches(events, result)
        assert len(rows) == 4
        expected = [100, 60, 100, 60] if index and kind == "piano_velocity" else [80]*4
        assert [r.velocity for r in rows] == expected
        for r in rows:
            assert r.hold_ms == ((125, 450)[index] if kind == "piano_gate" else 250)
            assert r.sustain_ms == (125 if index and kind == "piano_pedal" else 0)
            start = round(rate*r.start)
            end = round(rate*r.end)
            assert max(abs(signal[start:end])) == pytest.approx(.24*r.velocity/80, abs=.001)
            assert not signal[end:start+rate//2].any()


def test_duration_mode_only_changes_note_ends() -> None:
    bar = SCORES["piano_gate"][0]
    data = touch_example(bar)
    events, = midi_performances(data).values()
    result = compare(bar, next(iter(midi_voices(data).values())), 120, 0.)
    rows = touches(events, result)
    a, b = [sf.read(BytesIO(data))[0] for data in touch_preview(rows, result, pedal=False, hold_ticks=120)]
    np.testing.assert_array_equal(a[:1900], b[:1900])
    assert not a[2000:8000].any() and max(abs(b[2100:3800])) > .2
    assert not b[4000:8000].any()
