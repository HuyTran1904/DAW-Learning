from io import BytesIO
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.keyboard_practice import compare, preview
from coach.lesson_audio import SCORES
from coach.midi_reference import NoteEvent, lesson_midi, midi_voices


@pytest.mark.parametrize("kind", SCORES)
def test_both_bars_match_export_and_sound(kind: str) -> None:
    events, = midi_voices(lesson_midi(kind)).values()
    for bar, origin in zip(SCORES[kind], [0., 2.25]):
        result = compare(bar, events, 120, origin)
        assert result.matched == 4
        assert result.outside == sum(len(notes) for notes in SCORES[kind][int(origin == 0.)])
        reference, submit = preview(result)
        assert reference == submit
        x, rate = sf.read(BytesIO(reference))
        assert rate == 16000 and 0 < max(abs(x)) < .56


def test_chords_counts_direction_and_rests() -> None:
    events = [NoteEvent(.16, 60, True), NoteEvent(.20, 64, True), NoteEvent(.23, 64, True),
              NoteEvent(.5, 60, False), NoteEvent(1.2, 70, True), NoteEvent(6., 40, True)]
    result = compare(SCORES["lead_sheet_comp"][1], events, 60, .2)
    assert result.outside == 1 and result.matched == 1
    a, b, c, d = result.beats
    assert a.missing == (67,) and a.extra == (64,)
    assert a.offsets_ms == pytest.approx([-40, 0, 30])
    assert b.extra == (70,) and c.missing == (55, 59, 62) and not d.played
    left, right = preview(result)
    assert left != right


def test_offsets_preserved_in_preview() -> None:
    result = compare(SCORES["finger_crossing"][0], [NoteEvent(.15, 60, True)], 120, .2)
    left, right = [sf.read(BytesIO(clip))[0] for clip in preview(result)]
    assert np.argmax(abs(left) > .001) - np.argmax(abs(right) > .001) == 800
    assert np.argmax(abs(np.fft.rfft(right[:16000]))) == 262


def test_limits_and_absent_voice() -> None:
    bar = SCORES["keyboard_timing"][1]
    for bpm, origin in [(0, 0), (120, np.inf), (120, -.1), (241, 0)]:
        with pytest.raises(ValueError):
            compare(bar, [NoteEvent(0, 60, True)], bpm, origin)
    with pytest.raises(ValueError, match="Không có"):
        compare(bar, [NoteEvent(.5, 60, False)], 120, 0.)
    with pytest.raises(ValueError, match="32"):
        compare(bar, [NoteEvent(.1, 60, True)]*33, 120, 0.)
    with pytest.raises(ValueError, match="16 kHz"):
        preview(compare(bar, [NoteEvent(.1, 127, True)], 120, 0.))


def test_keyboard_panel_recovers_and_switches_to_b() -> None:
    app = AppTest.from_string("""
from coach.keyboard_ui import practice_panel
practice_panel('keyboard_timing')
""", default_timeout=20).run()
    with patch("streamlit.file_uploader", return_value=BytesIO(b"bad")):
        app.checkbox[0].check().run()
        assert app.warning and not app.exception
    with patch("streamlit.file_uploader", return_value=BytesIO(lesson_midi("keyboard_timing"))):
        app.radio[0].set_value("B").run()
        assert not app.exception
        app.checkbox[1].check().run()
        assert not app.exception and app.get("iframe")
        assert any("4/4 phách" in row.value for row in app.markdown)
