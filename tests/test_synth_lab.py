from dataclasses import replace
from io import BytesIO
import json
from zipfile import ZipFile

import mido
import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach import beat_lab, cadence_lab
from coach.synth_lab import (PRESETS, RATE, Note, Patch, demo, envelope, measure, oscillator,
                             package, read_midi, render, restore, settings)


@pytest.mark.parametrize("shape,partials", [("Sin", [1]), ("Tam giác", [1, 3, 5]),
                                           ("Vuông", [1, 3, 5]), ("Răng cưa", [1, 2, 3, 4, 5])])
def test_wavetable_band_limit(shape: str, partials: list[int]) -> None:
    x = oscillator(shape, 4000., RATE)
    spec = abs(np.fft.rfft(x))
    assert list(np.flatnonzero(spec > .01*spec.max())) == [4000*i for i in partials]
    if shape == "Tam giác":
        assert spec[12000]/spec[4000] == pytest.approx(1/9, abs=.0001)


def test_envelope_release_from_early_note_off() -> None:
    patch = Patch(attack=200, decay=100, sustain=30, release=100)
    short = envelope(patch, RATE//10)
    assert len(short) == RATE//5+1
    assert short[0] == short[-1] == 0
    assert short.max() == .5 and np.argmax(short) == RATE//10
    assert np.all(np.diff(short[RATE//10:]) < 0)
    long = envelope(patch, RATE)
    assert long[RATE//5] == 1 and long[RATE] == .3 and long[-1] == 0


def test_filter_levels_and_solo() -> None:
    notes = (Note(0., 1., 57, 90),)
    s = render(notes, Patch(cutoff=9000), Patch(cutoff=300))
    a, b = [measure(x) for x in s.tracks[:, 0]]
    assert a.rms == pytest.approx(b.rms)
    assert a.high_percent > 20*b.high_percent
    assert not s.tracks[:, 1].any()
    assert measure(s.tracks[0, 1]).first_ms is None
    raw = render(notes, *s.patches, balance=False)
    assert raw.gains[0] == raw.gains[1]
    assert measure(raw.tracks[0, 0]).rms > measure(raw.tracks[1, 0]).rms


def test_frequency_shift_and_layer_onsets() -> None:
    notes = (Note(0., .8, 57, 100), Note(1., 2., 57, 100))
    s = render(notes, Patch(), Patch(layer="Nửa sau", shape="Sin", octave=1, cents=20))
    assert s.midpoint == 1.
    assert not s.tracks[1, 1, :RATE].any()
    peak = np.argmax(abs(np.fft.rfft(s.tracks[1, 1, RATE:2*RATE])))
    assert peak == pytest.approx(440*2**(20/1200), abs=1)
    assert np.max(abs(s.tracks.sum(axis=1))) <= .800001
    assert not s.tracks[0, 1].any()


def test_export_mix_and_presets() -> None:
    s = render(demo(), Patch(), PRESETS["Thêm lớp ở nửa sau"])
    data = package(s)
    assert data == package(s)
    with ZipFile(BytesIO(data)) as z:
        assert restore(z.read("synth.json")) == s.patches
        assert len(z.read("notes.csv").splitlines()) == 21
        for expected, actual in zip(demo(), read_midi(z.read("Synth.mid")), strict=True):
            assert expected.pitch == actual.pitch and expected.velocity == actual.velocity
            assert (actual.start, actual.stop) == pytest.approx((expected.start, expected.stop))
        for side in "AB":
            main, layer, mix = [sf.read(BytesIO(z.read(side+"/"+part+".wav")))[0]
                                for part in ("Main", "Layer", "Mix")]
            np.testing.assert_allclose(main+layer, mix, atol=2/2**23)
            assert not layer[:RATE*4].any() and layer.any() == (side == "B")
            assert sf.info(BytesIO(z.read(side+"/Mix.wav"))).subtype == "PCM_24"
            assert len(mix) == round(8.2*RATE)


def test_lesson_midi_sources() -> None:
    progression = read_midi(cadence_lab.midi(cadence_lab.Lesson(ninths=True), True))
    assert len(progression) == 15 and max(n.stop for n in progression) == pytest.approx(6.9)
    notes = read_midi(beat_lab.midi(beat_lab.Pattern(), True))
    assert len(notes) == 4 and all(n.pitch == 33 for n in notes)
    assert notes[0].start == pytest.approx(.03)
    with ZipFile(BytesIO(package(render(notes, Patch(), PRESETS["Bass ngắn"])))) as archive:
        assert "Synth.mid" not in archive.namelist()


@pytest.mark.parametrize("field,value", [("attack", 0), ("decay", True), ("sustain", -1),
                                        ("wave", "noise"), ("octave", 1.1), ("cents", 26),
                                        ("layer", "x"), ("level", 1), ("release", 1501)])
def test_patch_bounds(field: str, value: object) -> None:
    obj = json.loads(settings(Patch(), Patch()))
    obj["B"][field] = value
    with pytest.raises(ValueError):
        restore(json.dumps(obj).encode())


@pytest.mark.parametrize("data", [b"{", b"[]" , b"{}"*4096, b'{"format":"synth/1","A":{},"B":{}}'])
def test_invalid_json(data: bytes) -> None:
    with pytest.raises(ValueError):
        restore(data)


def test_bad_midi() -> None:
    for data in (b"bad", bytes(512*1024+1)):
        with pytest.raises(ValueError):
            read_midi(data)
    for count in (1, 2):
        file = mido.MidiFile()
        track = file.add_track()
        for _ in range(count):
            track.append(mido.Message("note_on", note=60, velocity=90))
        stream = BytesIO()
        file.save(file=stream)
        with pytest.raises(ValueError):
            read_midi(stream.getvalue())
    first = demo()[0]
    for notes in ((), (first,)*129, (replace(first, stop=16.01),), (replace(first, pitch=97),),
                  (replace(first, stop=14.),)*7):
        with pytest.raises(ValueError):
            render(notes, Patch(), Patch())


def test_synth_editor_capture_and_reset() -> None:
    app = AppTest.from_string("from coach.synth_ui import synth_panel\nsynth_panel()", default_timeout=20).run()
    app.checkbox[0].check().run()
    assert not app.exception and app.get("iframe")
    app.selectbox(key="synth-preset").set_value("Pad dài").run()
    app.button[0].click().run()
    assert app.slider(key="synth-attack").value == 330
    app.button[2].click().run()
    app.slider(key="synth-attack").set_value(20).run()
    app.button[1].click().run()
    assert app.slider(key="synth-attack").value == 330 and not app.exception


def test_isolation_retains_layer_position_and_short_attack() -> None:
    from coach.synth_lab import isolate
    session = render(demo(), Patch(), Patch(attack=440, layer="Nửa sau"))
    original = session.tracks.copy()
    early, late = isolate(session, 0), isolate(session, 10)
    assert early.extra == (False, False) and late.extra == (False, True)
    assert early.curves[1].max() == pytest.approx(.5)
    assert early.clips[0] == late.clips[0] and early.clips[1] != late.clips[1]
    held = isolate(session, 0, 1000)
    assert held.curves[1].max() == 1 and held.curves[1, held.held_frames] == .55
    assert 1000 in held.trace()["Thời gian (ms)"] and max(held.trace()["B"]) == 100
    np.testing.assert_array_equal(original, session.tracks)
    for i, duration in ((-1, 100), (0, 4001), (1, 0)):
        with pytest.raises(ValueError):
            isolate(session, i, duration)


def test_note_panel_hold() -> None:
    app = AppTest.from_string("from coach.synth_ui import synth_panel\nsynth_panel()", default_timeout=20).run()
    app.checkbox[0].check().run()
    app.checkbox(key="synth-isolate").check().run()
    assert not app.exception and any("nhả ở 220.00 ms" in x.value for x in app.markdown)
    app.checkbox(key="synth-try-hold").check().run()
    assert not app.exception and any("nhả ở 1000.00 ms" in x.value for x in app.markdown)
