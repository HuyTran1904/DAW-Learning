from io import BytesIO
from zipfile import ZipFile

import numpy as np

from coach.audio import analyze
from coach.midi_reference import melody, midi_voices
from coach.musical_analysis import pitch_contour, score_intervals
from coach.starter_project import project_zip, starter_audio


def test_reproducible_kit_matches_lesson_and_mixer() -> None:
    data = project_zip()
    assert data == project_zip()
    with ZipFile(BytesIO(data)) as archive:
        assert not archive.testzip()
        assert "120 BPM" in archive.read("Huong-dan.txt").decode("utf-8-sig")
        kick, clap, keys = (analyze(archive.read(f"Tracks/{name}.wav")).samples
                            for name in ("Kick", "Clap", "Keys"))
        for revised, version, gain in ((False, "A", 1.), (True, "B", 4/9)):
            wav = archive.read(f"Reference/{version}.wav")
            assert wav == starter_audio(revised)
            mix = analyze(wav)
            assert mix.rate == 22050 and mix.samples.shape == (88200, 1)
            assert mix.peak < 1
            # Independently quantized 16-bit stems can differ by a few LSBs.
            np.testing.assert_allclose(mix.samples, gain * kick + clap + keys, atol=3/32768)


def test_percussion_hits_match_midi_grid() -> None:
    with ZipFile(BytesIO(project_zip())) as archive:
        voices = midi_voices(archive.read("Buoi-01.mid"))
        tracks = {voice.name: melody(events) for voice, events in voices.items()}
        for name, note, grid in (("Kick", 36, np.arange(0, 4, .5)), ("Clap", 39, np.arange(.5, 4, 1))):
            assert tracks[name] == [(t, t + .125, note) for t in grid]
            signal = analyze(archive.read(f"Tracks/{name}.wav")).samples.ravel()
            blocks = np.abs(signal.reshape(8, -1))
            hits = np.flatnonzero(blocks[:, :1102].max(axis=1) > .05) / 2
            np.testing.assert_array_equal(hits, grid)


def test_keys_can_be_used_as_analyzer_example() -> None:
    with ZipFile(BytesIO(project_zip())) as archive:
        voices = midi_voices(archive.read("Buoi-01.mid"))
        notes = next(melody(events) for voice, events in voices.items() if voice.name == "Keys")
        assert notes == [(0, 1, 72), (1, 2, 79), (2, 3, 72), (3, 4, 79)]
        rows = pitch_contour(analyze(archive.read("Tracks/Keys.wav")))
        assert all(abs(row["median_cents"]) < 10 for row in score_intervals(rows, notes))
