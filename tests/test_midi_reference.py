from io import BytesIO
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from coach.midi_reference import audition, melody, midi_voices, octave_example
from coach.audio import analyze
from coach.lesson_audio import lesson_demo
from coach.musical_analysis import pitch_contour
from coach.musical_analysis import score_intervals, score_melody
from test_audio import wav


def test_target_range_distinguishes_octave_errors_from_missing_frames() -> None:
    rows = [{"time_s": i + .5, "f0_hz": 440 * 2 ** ((n - 69) / 12)}
            for i, n in enumerate((47, 36, 83, 72))]
    scores = score_intervals(rows, [(i, i+1, n) for i, n in enumerate((35, 36, 83, 84, 69))])
    assert [s["in_pitch_range"] for s in scores] == [False, True, True, False, True]
    assert [s["voiced_frames"] for s in scores] == [1, 1, 1, 1, 0]
    assert [s["median_cents"] for s in scores] == [None, 0, 0, None, None]
    assert [s["within_50_cents_pct"] for s in scores] == [None, 100, 100, None, None]


def song(*tracks: bytes, kind: int = 1, division: int = 480) -> bytes:
    header = b"MThd" + (6).to_bytes(4) + kind.to_bytes(2) + len(tracks).to_bytes(2) + division.to_bytes(2)
    chunks = []
    for events in tracks:
        body = events + bytes.fromhex("00 ff 2f 00")
        chunks.append(b"MTrk" + len(body).to_bytes(4) + body)
    return header + b"".join(chunks)


# Hand-encoded ticks independent of the MIDI reader. At tick 480 change 120 to 60 BPM.
TEMPO = bytes.fromhex("83 60 ff 51 03 0f 42 40")
NOTES = bytes.fromhex("00 90 45 64 87 40 45 00 00 90 47 50 83 60 80 47 40")
POLY = bytes.fromhex("00 91 3c 64 00 91 40 64 83 60 81 3c 00 00 81 40 00")


def test_shared_tempo_running_status_and_per_channel_validation() -> None:
    voices = midi_voices(song(TEMPO, NOTES, POLY))
    lead, harmony = voices
    assert (lead.track, lead.channel, harmony.channel) == (1, 0, 1)
    assert melody(voices[lead]) == [(0.,1.5,69), (1.5,2.5,71)]
    assert melody(voices[lead], -.25) == [(0.,1.25,69), (1.25,2.25,71)]
    assert melody(voices[lead], -1.5) == [(0.,1.,71)]
    with pytest.raises(ValueError, match="chồng nhau"):
        melody(voices[harmony])


def test_type_zero_matches_csv_and_default_tempo() -> None:
    voices = midi_voices(song(NOTES, kind=0))
    notes = melody(next(iter(voices.values())), .25)
    assert notes == [(.25,1.25,69), (1.25,1.75,71)]
    rows = [{"time_s":.5, "f0_hz":440.}, {"time_s":1.25, "f0_hz":494.}]
    assert score_intervals(rows, notes) == score_melody(rows, "start_s,end_s,midi\n.25,1.25,69\n1.25,1.75,71")


@pytest.mark.parametrize("data", [b"", song(NOTES)[:-3], song(TEMPO), song(NOTES, kind=2),
                                  song(NOTES, division=0), song(NOTES, division=0xe728),
                                  song(bytes.fromhex("00 ff 51 03 00 00 00")+NOTES), pytest.param(bytes(524289), id="oversize")])
def test_bad_file(data: bytes) -> None:
    with pytest.raises(ValueError):
        midi_voices(data)


def test_unclosed_note() -> None:
    voices = midi_voices(song(bytes.fromhex("00 90 45 64")))
    with pytest.raises(ValueError, match="điểm kết thúc"):
        melody(next(iter(voices.values())))


def test_analyzer_recovers_and_compares_midi(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1]/"app.py", entry)
    t = np.arange(120000)/48000
    audio = wav(.2*np.sin(2*np.pi*np.cumsum(np.where(t < 1.5, 440., 493.883))/48000))
    midi = b"broken"

    def upload(label: str, **kwargs) -> BytesIO:
        return BytesIO(midi if "MIDI" in label else audio)

    with patch("streamlit.file_uploader", side_effect=upload):
        app = AppTest.from_file(str(entry), default_timeout=30).run()
        app.button(key="studio-page-Audio Analyzer").click().run(timeout=30)
        next(x for x in app.selectbox if x.label == "Chọn phép đo").set_value("Cao độ đơn âm").run()
        next(x for x in app.radio if x.label == "Nguồn giai điệu tham chiếu").set_value("MIDI").run()
        assert app.error and not app.exception
        midi = song(TEMPO, NOTES, POLY)
        app.run()
        assert not app.error and not app.exception
        scores = app.dataframe[-1].value
        assert list(scores.midi) == [69,71]
        assert min(scores.within_50_cents_pct) > 95
        next(c for c in app.checkbox if c.label == "Nghe A/B với giai điệu MIDI").check().run()
        assert len(app.get("iframe")) == 1
        next(n for n in app.number_input if n.label.startswith("Dịch MIDI")).set_value(3.).run()
        assert any("sau bản thu" in note.value for note in app.info)


def test_academy_octave_and_synced_guide() -> None:
    notes = melody(next(iter(midi_voices(octave_example()).values())))
    assert notes == [(0., 2., 57), (2.25, 4.25, 69)]
    report = analyze(lesson_demo("octave"))
    scores = score_intervals(pitch_contour(report), notes)
    assert all(abs(row["median_cents"]) < 5 for row in scores)
    a, b = (analyze(data) for data in audition(report, notes, 1.))
    assert len(a.samples) == len(b.samples) == round(3.25*report.rate)
    assert a.rms == pytest.approx(b.rms, rel=1e-5)
    assert not b.samples[16000:20000].any()
    for clip, expected in ((b.samples[:16000, 0], 220), (b.samples[-16000:, 0], 440)):
        assert np.argmax(abs(np.fft.rfft(clip))) == expected


def test_preview_refuses_unplayable_notes_and_empty_windows() -> None:
    report = analyze(lesson_demo("octave"))
    with pytest.raises(ValueError, match="dải phát"):
        audition(report, [(0,1,127)], 0)
    with pytest.raises(ValueError, match="chưa có nốt"):
        audition(report, [(0,1,69)], 2)
    with pytest.raises(ValueError, match="im lặng"):
        audition(analyze(wav(np.zeros(48000))), [(0,1,69)], 0)
