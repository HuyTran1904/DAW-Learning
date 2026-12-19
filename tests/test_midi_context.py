from io import BytesIO
from unittest.mock import patch

import mido
import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.midi_reference import KeyEvent, PedalEvent


def chord_file() -> bytes:
    song = mido.MidiFile(ticks_per_beat=480)
    track = song.add_track("Keys")
    track.append(mido.MetaMessage("set_tempo", tempo=600000))
    for chord in [(52, 55, 59, 60, 62), (50, 53, 57, 60, 64)]:
        for n in chord:
            track.append(mido.Message("note_on", note=n, velocity=80))
        for i, n in enumerate(chord):
            track.append(mido.Message("note_off", note=n, time=480 if not i else 0))
    data = BytesIO()
    song.save(file=data)
    return data.getvalue()


@pytest.mark.parametrize("quality,notes", [
    ("Cmaj7",(48,52,55,59)), ("Cm7",(48,51,55,58)), ("Cadd9",(48,52,55,62)),
    ("Cmaj9",(52,55,59,60,62)), ("Cm9",(48,51,55,58,62)), ("Cm11",(48,51,55,58,62,65)),
    ("C13",(48,52,55,58,62,65,69))])
def test_named_chords_and_inversions(quality: str, notes: tuple[int, ...]) -> None:
    from coach.midi_context import chord_at
    chord = chord_at([KeyEvent(0, n, True, 80) for n in notes], .1)
    assert quality in chord.names
    assert chord.notes[0] == min(notes)


def test_rootless_ambiguity_and_sustain() -> None:
    from coach.midi_context import chord_at
    events = [KeyEvent(0,n,True,80) for n in (52,55,59,62)]
    assert "Cmaj9" not in chord_at(events,.1).names
    assert {"Em7","G6"} <= set(chord_at(events,.1).names)
    events += [PedalEvent(.2,127),KeyEvent(.3,52,False,0),PedalEvent(.5,0)]
    assert chord_at(events,.4).pedal and 52 in chord_at(events,.4).notes
    assert not chord_at(events,.6).pedal and 52 not in chord_at(events,.6).notes


@pytest.mark.parametrize("gap", [.2, .15, .075])
def test_hat_roll_triplet_and_straight(gap: float) -> None:
    from coach.midi_context import hat_bar
    rows = []
    for i in range(round(.6/gap)):
        rows.extend((KeyEvent(i*gap,42,True,90-i),KeyEvent(i*gap+.03,42,False,0)))
    pattern = hat_bar(rows,100,0,42,0)
    assert pattern.hits[0].length == pytest.approx(.03)
    assert pattern.hits[-1].velocity == 91-len(rows)//2
    assert pattern.gaps_ms[0] == pytest.approx(1000*gap)
    a,b = (sf.read(BytesIO(w))[0] for w in pattern.clips)
    assert len(a) == len(b) == 57600
    assert np.array_equal(a,b) == (gap == .15)
    with pytest.raises(ValueError):
        hat_bar(rows,100,0,46,0)


def test_chord_panel_without_wav(isolated_app: str) -> None:
    data = chord_file()
    def upload(*args: object, **kwargs: object) -> BytesIO | None:
        return BytesIO(data) if kwargs.get("key") == "context-midi-voicing" else None
    with patch("streamlit.file_uploader", side_effect=upload):
        app = AppTest.from_file(isolated_app, default_timeout=25).run()
        app.radio(key="page").set_value("Chấm bài sản xuất").run()
        app.selectbox(key="grading_skill").set_value("voicing").run()
        app.toggle(key="context-voicing").set_value(True).run()
        assert not app.exception
        assert any("Cmaj9" in item.value for item in app.markdown)
        assert app.get("iframe")


def hats_file(change: bool) -> bytes:
    song = mido.MidiFile(ticks_per_beat=480)
    conductor = song.add_track("Tempo")
    conductor.append(mido.MetaMessage("set_tempo", tempo=600000))
    if change:
        conductor.append(mido.MetaMessage("set_tempo", time=480, tempo=500000))
    track = song.add_track("Drums")
    for i in range(12):
        track.append(mido.Message("note_on", note=42, time=120 if i else 0, velocity=95-i))
        track.append(mido.Message("note_off", note=42, time=40))
    data = BytesIO()
    song.save(file=data)
    return data.getvalue()


def test_hat_panel_requires_explicit_note_and_fresh_tempo() -> None:
    app = AppTest.from_string("from coach.midi_context_ui import midi_panel\nmidi_panel('pocket')").run()
    with patch("streamlit.file_uploader", return_value=BytesIO(hats_file(False))):
        app.toggle[0].set_value(True).run()
        assert not app.get("iframe")
        app.selectbox[1].set_value(42).run()
        assert not app.exception and app.get("iframe")
        table = app.dataframe[0].value
        assert len(table) == 12 and table["Đến nốt sau (ms)"][0] == 200
        assert table["Giữ (ms)"][0] == 50
    with patch("streamlit.file_uploader", return_value=BytesIO(hats_file(True))):
        app.run()
        assert not app.get("iframe") and not app.dataframe
        assert any("Tempo đổi" in info.value for info in app.info)
