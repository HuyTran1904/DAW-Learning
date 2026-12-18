import csv
from io import BytesIO
import json
from zipfile import ZipFile

import mido
import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.beat_lab import LANES, PPQ, RATE, Pattern, kit, load_pattern, render, schedule
from coach.midi_reference import midi_voices


@pytest.mark.parametrize("bpm", [60, 97, 120, 157, 160])
def test_dense_grid_midi_pcm_and_reconstructed_mix(bpm: int) -> None:
    pattern = Pattern(bpm, 65, 40, (tuple(range(1, 17)),)*4)
    session = render(pattern)
    package = kit(session)
    assert kit(render(pattern)) == package
    with ZipFile(BytesIO(package)) as z:
        assert load_pattern(z.read("beat.json")) == pattern
        assert len(list(csv.DictReader(z.read("timing.csv").decode("utf-8-sig").splitlines()))) == 64
        for revised, folder in enumerate("AB"):
            midi = z.read(folder+"/Beat.mid")
            song = mido.MidiFile(file=BytesIO(midi))
            assert song.length == pytest.approx(pattern.seconds(4*PPQ))
            voices = midi_voices(midi)
            assert [v.name for v in voices] == list(LANES)
            for lane, events in enumerate(voices.values()):
                notes = [e for e in events if e.pressed]
                assert len(notes) == 16
                for index, event in enumerate(notes):
                    expected = (index/4 + (.075 if revised and index%2 else 0))*60/bpm
                    if lane == 3 and revised:
                        expected += .04
                    assert event.seconds == pytest.approx(expected, abs=.00025)
            mix, rate = sf.read(BytesIO(z.read(folder+"/Mix.wav")))
            assert rate == RATE and len(mix) == round(song.length*RATE)
            assert abs(mix).max() < .851
            stems = [sf.read(BytesIO(z.read(f"{folder}/{name}.wav")))[0] for name in LANES]
            np.testing.assert_allclose(sum(stems), mix, atol=4/32768)
            assert session.pair()[revised] == z.read(folder+"/Mix.wav")


def test_only_one_bass_note_moves_and_click_stays_on_grid() -> None:
    pattern = Pattern(swing=50, bass_step=1)
    session = render(pattern)
    assert session.pair(0)[0] == session.pair(0)[1]
    assert session.pair(1)[0] == session.pair(1)[1]
    assert session.pair(2)[0] == session.pair(2)[1]
    a, b = session.tracks[:, 3]
    assert np.flatnonzero(b)[0] - np.flatnonzero(a)[0] == round(.03*RATE)
    np.testing.assert_array_equal(a[RATE//2:], b[RATE//2:])
    assert render(Pattern(swing=50, bass_ms=0)).pair()[0] == render(Pattern(swing=50, bass_ms=0)).pair()[1]


def test_swing_hits_and_empty_tracks() -> None:
    pattern = Pattern(120, 60, 30, ((), (), (2,), (2,)))
    session = render(pattern)
    assert [pattern.seconds(h.tick) for h in schedule(pattern, True)] == pytest.approx([.15,.18])
    assert not session.tracks[:, :2].any()
    assert np.flatnonzero(session.tracks[1, 2])[0] == round(.15*RATE)
    assert np.flatnonzero(session.tracks[1, 3])[0] == round(.18*RATE)+1


@pytest.mark.parametrize("field,value", [("steps", [[1], [0], [], []]), ("steps", [[1,1], [], [], []]),
                                         ("steps", [[]]), ("bpm", True), ("swing", 66), ("bass_ms", -1),
                                         ("format", "other"), ("bass_step", 2)])
def test_invalid_config(field: str, value: object) -> None:
    data = json.loads(Pattern().config())
    data[field] = value
    with pytest.raises(ValueError):
        load_pattern(json.dumps(data).encode())


def test_panel_solo_and_reset() -> None:
    app = AppTest.from_string("from coach.beat_lab_ui import beat_panel\nbeat_panel()", default_timeout=20).run()
    app.checkbox[0].check().run()
    assert not app.exception and app.get("iframe")
    app.slider[1].set_value(50)
    app.selectbox[0].set_value(7).run()
    assert any("Bass bước 7" in m.value for m in app.markdown)
    app.radio[0].set_value("Kick").run()
    assert any("Không có đầu nốt" in m.value for m in app.info)
    app.button[0].click().run()
    assert not app.exception and app.slider[1].value == 58


@pytest.mark.parametrize("bpm,bar,step", [(60, 1, 1), (97, 5, 7), (160, 8, 16)])
def test_eight_bar_revision_changes_one_event(bpm: int, bar: int, step: int) -> None:
    from coach.beat_lab import eight_bars

    pattern = Pattern(bpm, 65, 40, ((1, 5, 9, 13), (5, 13), (2, 4, 8), (1, 7, 16)))
    exercise = eight_bars(pattern, bar, step)
    assert exercise.after-exercise.before == pytest.approx(.040, abs=.00025)
    with ZipFile(BytesIO(exercise.package)) as z:
        assert load_pattern(z.read("beat.json")).bass_step == step
        midi_a, midi_b = [midi_voices(z.read(name+".mid")) for name in "AB"]
        changed = [(v.name, a.seconds, b.seconds) for v in midi_a
                   for a, b in zip(midi_a[v], midi_b[v]) if a.pressed and abs(a.seconds-b.seconds)>1e-8]
        assert len(changed) == 1 and changed[0][0] == "Bass"
        assert changed[0][1:] == pytest.approx((exercise.before, exercise.after))
        a, b = [sf.read(BytesIO(z.read(name+".wav")))[0] for name in "AB"]
        assert len(a) == len(b) == round(pattern.seconds(32*PPQ)*RATE)
        differences = np.flatnonzero(a != b)
        assert differences[0] == round(exercise.before*RATE)+1
        assert differences[-1] <= round((exercise.after+.24)*RATE)
        assert all(sf.info(BytesIO(clip)).duration <= 1.45 for clip in exercise.clips)


def test_reject_nonexistent_edit() -> None:
    from coach.beat_lab import eight_bars
    with pytest.raises(ValueError):
        eight_bars(Pattern(), 4, 2)
    with pytest.raises(ValueError):
        eight_bars(Pattern(bass_ms=0), 1, 1)


def test_delayed_bass_releases_before_adjacent_trigger() -> None:
    from coach.beat_lab import eight_bars, midi

    pattern = Pattern(160, 65, 40, ((1,), (), (), (2, 3)), 2)
    with ZipFile(BytesIO(eight_bars(pattern, 5, 2).package)) as archive:
        for data, bars in [(midi(pattern, True), 1), (archive.read("B.mid"), 8)]:
            bass = mido.MidiFile(file=BytesIO(data)).tracks[4]
            notes = [msg for msg in bass if not msg.is_meta]
            assert [msg.type for msg in notes] == ["note_on", "note_off"] * (2*bars)
            offset = 0 if bars == 1 else 16
            assert notes[offset+1].time > 0
            assert notes[offset+2].time == 0
            assert sum(msg.time for msg in bass) == bars*4*PPQ
