from io import BytesIO
from pathlib import Path
from shutil import copyfile

import mido
import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.curriculum import BY_ID
from coach.lesson_audio import GUIDES, RATE, lesson_demo
from coach.lesson_checks import CHECKS, responses, save_response
from coach.midi_reference import lesson_midi, midi_voices
from coach.settings_ui import erase_library


def test_catalog_and_audio_contract() -> None:
    assert CHECKS.keys() == BY_ID.keys()
    assert {q.demo for q in CHECKS.values()} == GUIDES.keys()
    for check in CHECKS.values():
        assert check.minutes > 0 and check.answer != check.alternative
    for demo in GUIDES:
        wav = lesson_demo(demo)
        assert wav == lesson_demo(demo)
        report = analyze(wav)
        assert report.rate == RATE and len(report.samples) == int(RATE * 4.25)
        assert np.max(abs(report.samples)) < 1
        assert not np.any(report.samples[2*RATE:int(2.25*RATE)])
    samples = analyze(lesson_demo("gain")).samples
    assert np.max(abs(samples[-2*RATE:])) / np.max(abs(samples[:2*RATE])) == pytest.approx(10**(-6/20), abs=.001)
    stereo = analyze(lesson_demo("polarity")).samples
    assert np.max(abs(stereo[-2*RATE:].mean(axis=1))) < .00004


@pytest.mark.parametrize("skill,beat,a,b", [
    ("bass_808", 2, [37], [36]),
    ("sample_chop", 1, [64], [67]),
    ("sample_chop", 2, [67], [64]),
    ("hook_writing", 3, [64], [60]),
    ("countermelody", 2, [], [48]),
    ("countermelody", 3, [], [50]),
    ("transitions", 2, [55], []),
    ("transitions", 3, [72], [72]),
    ("modes", 3, [70], [71]),
    ("modulation", 2, [50, 57, 60, 65], [50, 57, 60, 66]),
    ("substitution", 1, [48, 55, 60, 64], [45, 52, 60, 64]),
    ("improvisation", 1, [64], []),
    ("improvisation", 3, [], [67]),
])
def test_lesson_score(skill: str, beat: int, a: list[int], b: list[int]) -> None:
    demo = CHECKS[skill].demo
    midi = lesson_midi(demo)
    assert midi == lesson_midi(demo)
    assert mido.MidiFile(file=BytesIO(midi)).length == pytest.approx(4.25)
    events = next(iter(midi_voices(midi).values()))
    samples = analyze(lesson_demo(demo)).samples[:, 0]
    for start, notes in ((beat / 2, a), (2.25 + beat / 2, b)):
        assert [e.midi for e in events if e.pressed and e.seconds == start] == notes
        assert [e.midi for e in events if not e.pressed and e.seconds == start + .5] == notes
        part = samples[int(start * RATE):int((start + .5) * RATE)]
        if not notes:
            assert not np.any(part)
            continue
        spectrum = abs(np.fft.rfft(part * np.hanning(len(part)), n=RATE))
        peaks = np.where((spectrum[1:-1] > spectrum[:-2]) &
                         (spectrum[1:-1] > spectrum[2:]) &
                         (spectrum[1:-1] > .5 * spectrum.max()))[0] + 1
        assert peaks == pytest.approx([440 * 2 ** ((n - 69) / 12) for n in notes], abs=.6)


def test_sample_chop_preserves_each_audio_slice() -> None:
    samples = analyze(lesson_demo("sample_chop")).samples[:, 0]
    original = samples[:2 * RATE].reshape(4, -1)
    rearranged = samples[-2 * RATE:].reshape(4, -1)
    np.testing.assert_array_equal(rearranged, original[[0, 2, 1, 3]])


def demo_sections(skill: str) -> tuple[np.ndarray, np.ndarray]:
    samples = analyze(lesson_demo(CHECKS[skill].demo)).samples[:, 0]
    return samples[:2 * RATE], samples[-2 * RATE:]


@pytest.mark.parametrize("skill,low,high", [("mic_placement", 60, 100), ("de_essing", 4400, 7100)])
def test_vocal_onsets(skill: str, low: int, high: int) -> None:
    a, b = demo_sections(skill)
    for original, edited in zip(np.split(a, 4), np.split(b, 4)):
        end = round(.08 * RATE)
        np.testing.assert_array_equal(original[end:], edited[end:])
        np.testing.assert_allclose(edited[:end], .25 * original[:end], atol=4e-5)
        power = abs(np.fft.rfft(original[:end], n=RATE)) ** 2
        assert power[low:high + 1].sum() > .85 * power.sum()


def test_vocal_eq_and_harmony() -> None:
    a, b = demo_sections("vocal_eq")
    window = slice(RATE // 10, RATE // 5)
    before, after = [abs(np.fft.rfft(x[window], n=RATE)) for x in (a, b)]
    for hz in (220, 440, 1100):
        assert after[hz] == pytest.approx(before[hz], rel=.001)
    assert after[660] == pytest.approx(before[660] / 2, rel=.001)

    a, b = demo_sections("vocal_arrangement")
    np.testing.assert_array_equal(a[:RATE], b[:RATE])
    for extra in np.split((b - a)[RATE:], 2):
        assert np.argmax(abs(np.fft.rfft(extra, n=RATE))) == 262


def test_delay_only_repeats_last_syllable() -> None:
    a, b = demo_sections("delay_throw")
    delay = RATE // 4
    np.testing.assert_array_equal(a[:-delay], b[:-delay])
    assert not a[-delay:].any() and b[-delay:].any()
    np.testing.assert_allclose(b[-delay:], .55 * a[-2 * delay:-delay], atol=4e-5)


@pytest.mark.parametrize("kind", ["polarity", "stereo_width"])
def test_mono_preview_matches_download(kind: str) -> None:
    stereo = analyze(lesson_demo(kind)).samples
    mono = analyze(lesson_demo(kind, mono=True)).samples
    assert stereo.shape[1] == 2 and mono.shape[1] == 1
    np.testing.assert_allclose(mono[:, 0], stereo.mean(axis=1), atol=1 / 32768)
    if kind == "stereo_width":
        np.testing.assert_array_equal(mono[:2 * RATE], mono[-2 * RATE:])
        side = stereo[:, 0] - stereo[:, 1]
        assert not side[:2 * RATE].any()
        assert np.argmax(abs(np.fft.rfft(side[-RATE:]))) == 660


def test_transient_and_sidechain_recovery() -> None:
    a, b = demo_sections("transient_shape")
    for dry, edited in zip(np.split(a, 4), np.split(b, 4)):
        end = round(.03 * RATE)
        np.testing.assert_array_equal(dry[end:], edited[end:])
        np.testing.assert_allclose(.25 * dry[:RATE // 50], edited[:RATE // 50], atol=4e-5)
    a, b = demo_sections("sidechain")
    for dry, edited in zip(np.split(a, 4), np.split(b, 4)):
        for ms in (50, 150, 250):
            i = ms * RATE // 1000 + 30
            # The 800 Hz trigger is at a zero crossing here.
            assert edited[i] / dry[i] == pytest.approx(.2 + .8 * i / (.3 * RATE), abs=.001)
        end = round(.3 * RATE)
        np.testing.assert_array_equal(dry[end:], edited[end:])


def test_mix_automation_changes_only_the_middle_high_part() -> None:
    a, b = demo_sections("mix_automation")
    np.testing.assert_array_equal(a[:RATE // 2], b[:RATE // 2])
    np.testing.assert_array_equal(a[-RATE // 2:], b[-RATE // 2:])
    original, edited = [abs(np.fft.rfft(x[3 * RATE // 4:5 * RATE // 4])) for x in (a, b)]
    assert edited[55] / original[55] == pytest.approx(1, abs=.001)
    assert edited[220] / original[220] == pytest.approx(10 ** (-3 / 20), abs=.001)


@pytest.mark.parametrize("skill", ["reference_mix", "saturation"])
def test_level_matched_spectra(skill: str) -> None:
    a, b = demo_sections(skill)
    assert np.mean(a ** 2) == pytest.approx(np.mean(b ** 2), rel=.0001)
    original, edited = [abs(np.fft.rfft(x[RATE // 2:3 * RATE // 2])) for x in (a, b)]
    if skill == "reference_mix":
        assert original[110] / original[880] == pytest.approx(.5, abs=.001)
        assert edited[110] / edited[880] == pytest.approx(2, abs=.001)
    else:
        for harmonic in (660, 1100):
            assert original[harmonic] < .001 * original[220]
            assert edited[harmonic] > .01 * edited[220]


def test_answer_revision_and_erase(tmp_path: Path) -> None:
    path = tmp_path / "study.db"
    check = CHECKS["gain_staging"]
    save_response(path, check.skill, check.alternative)
    with pytest.raises(ValueError):
        save_response(path, check.skill, "")
    assert responses(path) == {check.skill: check.alternative}
    save_response(path, check.skill, check.answer)
    assert responses(path) == {check.skill: check.answer}
    erase_library(path)
    assert responses(path) == {}


def test_quiz_reopens_without_marking_practice(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    def open_skill() -> AppTest:
        app = AppTest.from_file(str(entry), default_timeout=20).run()
        return app.sidebar.radio[0].set_value("Cây kỹ năng").run()
    check = CHECKS["signal_flow"]
    app = open_skill()
    next(s for s in app.selectbox if s.label == check.question).set_value(check.answer)
    next(b for b in app.button if b.label == "Kiểm tra và lưu").click().run()
    reopened = open_skill()
    assert not reopened.exception
    assert next(s for s in reopened.selectbox if s.label == check.question).value == check.answer
    assert not any(box.value for box in reopened.checkbox)
    reopened.sidebar.radio[0].set_value("Bài tập và tiến độ").run()
    assert reopened.dataframe[0].value.iloc[0]["Câu hỏi kiến thức"] == "Đúng"


def test_planner_recommends_current_mistake_and_opens_lesson(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    check = CHECKS["pulse"]
    path = tmp_path / "practice.sqlite3"
    save_response(path, check.skill, check.alternative)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Lịch học ngày").run()
    buttons = [b for b in app.button if (b.key or "").startswith("planned-")]
    assert buttons[0].key == "planned-pulse"
    buttons[0].click().run()
    assert app.selectbox(key="selected_skill").value == check.skill
    next(s for s in app.selectbox if s.label == check.question).set_value(check.answer)
    next(b for b in app.button if b.label == "Kiểm tra và lưu").click().run()
    app.sidebar.radio[0].set_value("Lịch học ngày").run()
    buttons = [b for b in app.button if (b.key or "").startswith("planned-")]
    assert buttons[0].key == "planned-signal_flow"
    assert not app.exception
