from datetime import date
from pathlib import Path
from shutil import copyfile

import numpy as np
from scipy.signal import find_peaks
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.ear_training import CHOICES, attempts, due_reviews, make_trial, record, trial_choices
from coach.history import database


def audible_frequencies(samples: np.ndarray, rate: int) -> np.ndarray:
    spectrum = np.abs(np.fft.rfft(samples * np.hanning(len(samples))))
    bins, _ = find_peaks(spectrum, height=.4 * spectrum.max())
    return bins * rate / len(samples)


def test_fine_pitch_matches_cents_including_unison() -> None:
    for level, distance in enumerate((50, 25, 10)):
        seen = set()
        for index in range(16):
            trial = make_trial("Độ lệch cao độ", index, level)
            report = analyze(trial.audio)
            # Zero padding gives enough resolution to distinguish 10 cents.
            peaks = [np.argmax(abs(np.fft.rfft(segment * np.hanning(len(segment)), n=160000)))
                     for segment in (report.samples[:32000, 0], report.samples[-32000:, 0])]
            measured = 1200 * np.log2(peaks[1] / peaks[0])
            assert abs(measured - (trial.correct - 1) * distance) < .6
            seen.add(trial.correct)
        assert seen == {0, 1, 2}


def test_sevenths_match_four_pitches_in_wav() -> None:
    for level in range(3):
        seen = set()
        for index in range(20):
            trial = make_trial("Hợp âm bảy", index, level)
            report = analyze(trial.audio)
            root, = audible_frequencies(report.samples[:32000, 0], report.rate)
            notes = audible_frequencies(report.samples[-32000:, 0], report.rate)
            expected = ((0, 4, 7, 11), (0, 4, 7, 10), (0, 3, 7, 10), (0, 3, 6, 10))
            np.testing.assert_allclose(12*np.log2(notes/root), expected[trial.correct], atol=.04)
            seen.add(trial.correct)
        assert seen == set(range(level+2))


def test_cadence_tonic_and_deceptive_endings() -> None:
    for level in range(3):
        seen = set()
        for index in range(12):
            trial = make_trial("Chuyển hợp âm sau V7", index, level)
            report = analyze(trial.audio)
            a = audible_frequencies(report.samples[:32000, 0], report.rate)
            root = a[0] if level == 0 else a[-1]/2
            dominant = audible_frequencies(report.samples[-32000:-16000, 0], report.rate)
            ending = audible_frequencies(report.samples[-16000:, 0], report.rate)
            np.testing.assert_allclose(12*np.log2(dominant/root), [-5, -1, 2, 5], atol=.09)
            notes = np.rint(12*np.log2(ending/root)).astype(int)
            assert sorted(notes % 12) == ([0, 4, 9] if trial.correct else [0, 4, 7])
            if level == 2:
                assert notes[0] == 4
            seen.add(trial.correct)
        assert seen == {0, 1}


def test_intervals_match_decoded_notes() -> None:
    expected = (12, 7, 4, 2, 5, 3)
    for level in range(3):
        seen, directions = set(), set()
        for index in range(30):
            trial = make_trial("Nhận diện quãng", index, level)
            report = analyze(trial.audio)
            a, = audible_frequencies(report.samples[:32000, 0], report.rate)
            b, = audible_frequencies(report.samples[-32000:, 0], report.rate)
            semitones = 12*np.log2(b/a)
            assert abs(abs(semitones)-expected[trial.correct]) < .05
            directions.add(np.sign(semitones))
            seen.add(trial.correct)
        assert seen == set(range(len(trial_choices("Nhận diện quãng", level))))
        assert directions == ({1, -1} if level == 2 else {1})


def test_inversions_match_intervals_between_voices() -> None:
    for level in range(3):
        seen = set()
        for index in range(16):
            trial = make_trial("Thế đảo hợp âm", index, level)
            report = analyze(trial.audio)
            notes = audible_frequencies(report.samples[-32000:, 0], report.rate)
            gaps = tuple(np.rint(12 * np.diff(np.log2(notes))).astype(int))
            accepted = ({(4,3), (3,4)}, {(3,5), (4,5)}, {(5,4), (5,3)})
            assert gaps in accepted[trial.correct]
            seen.add(trial.correct)
        assert seen == set(range(len(trial_choices("Thế đảo hợp âm", level))))


def test_new_question_reopens_alongside_old_history(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    path = tmp_path / "practice.sqlite3"
    topic = "Nhận diện quãng"
    for index in range(3):
        answer = make_trial(topic, index, 0).correct
        record(path, topic, index, 0, answer, answer)
    old = make_trial("Cao độ", 0, 0)
    record(path, "Cao độ", 0, 0, old.correct, old.correct)

    def open_page() -> AppTest:
        app = AppTest.from_file(str(entry), default_timeout=20).run()
        return app.sidebar.radio[0].set_value("Luyện tai").run()

    app = open_page()
    app.selectbox(key="ear_topic").set_value(topic).run()
    current = next(r for r in app.radio if r.label == "Bạn nghe thấy gì?")
    assert len(current.options) == 5
    answer = make_trial(topic, 3, 1).correct
    current.set_value(CHOICES[topic][answer])
    next(b for b in app.button if b.label == "Kiểm tra").click().run()
    assert attempts(path, topic)[-1] == (1, answer, answer)
    app = open_page()
    assert app.selectbox(key="ear_topic").value == "Cao độ" and len(app.get("audio")) == 2
    app.selectbox(key="ear_topic").set_value(topic).run()
    next(s for s in app.selectbox if s.label == "Câu muốn nghe lại").set_value(0).run()
    assert any(make_trial(topic, 0, 0).explanation == t.value for t in app.markdown)
    assert not app.exception
    with database(path) as conn:
        conn.execute("UPDATE ear_attempts SET saved='2026-12-01 00:00:00'")
    assert (date(2026, 12, 5), topic) in due_reviews(path, date(2026, 12, 5))


def test_groove_answers_against_measured_transient_times() -> None:
    from scipy.signal import butter, sosfiltfilt

    rate = 16000

    def pulse_centres(clip: np.ndarray, band: tuple[int, int]) -> np.ndarray:
        sos = butter(3, band, btype="bandpass", fs=rate, output="sos")
        filtered = sosfiltfilt(sos, clip)
        energy = np.convolve(filtered**2, np.ones(128)/128, mode="same")
        peaks, _ = find_peaks(energy, height=energy.max()*.6, distance=rate//3)
        assert len(peaks) == 4
        return peaks / rate

    for topic in ("Bass và phách", "Swing"):
        for level in range(3):
            answers_seen = set()
            for i in range(12):
                trial = make_trial(topic, i, level)
                signal = analyze(trial.audio).samples[:, 0]
                a, b = signal[:32000], signal[-32000:]
                steady, moved = ((1200, 1800), (65, 200)) if topic == "Bass và phách" else ((500, 900), (1500, 2100))
                anchor = pulse_centres(a, steady)
                np.testing.assert_allclose(pulse_centres(b, steady), anchor, atol=.001)
                period = np.median(np.diff(anchor))
                magnitude = (.090, .055, .025)[level] if topic == "Bass và phách" else period*(.12,.08,.04)[level]
                expected = magnitude if trial.correct else -magnitude
                np.testing.assert_allclose(pulse_centres(b, moved) - pulse_centres(a, moved), expected, atol=.002)
                answers_seen.add(trial.correct)
            assert answers_seen == {0, 1}


def test_gap_in_history_and_round_trip_to_groove_lesson(tmp_path: Path) -> None:
    from coach.curriculum import BY_ID
    from coach.ear_training import TOPICS
    assert set(TOPICS) == set(CHOICES)
    assert len({t.seed for t in TOPICS.values()}) == len(TOPICS)
    assert {t.lesson for t in TOPICS.values()} <= BY_ID.keys()

    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    path = tmp_path / "practice.sqlite3"
    old = make_trial("Swing", 8, 1)
    record(path, "Swing", 8, 1, old.correct, old.correct)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Luyện tai").run()
    app.selectbox(key="ear_topic").set_value("Swing").run()
    assert any(old.explanation == t.value for t in app.markdown)
    assert app.subheader[0].value.startswith("Câu 10")
    next(b for b in app.button if b.label.startswith("Mở bài ")).click().run()
    assert app.selectbox(key="selected_skill").value == "groove"
    next(b for b in app.button if b.label == "Luyện tai · Bass và phách").click().run()
    assert app.selectbox(key="ear_topic").value == "Bass và phách" and not app.exception


def test_sevenths_adapt_and_link_to_cadence(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Luyện tai").run()
    topic = "Hợp âm bảy"
    app.selectbox(key="ear_topic").set_value(topic).run()
    for index in range(3):
        trial = make_trial(topic, index, 0)
        radio = next(r for r in app.radio if r.label == "Bạn nghe thấy gì?")
        assert len(radio.options) == 2
        radio.set_value(CHOICES[topic][trial.correct])
        next(b for b in app.button if b.label == "Kiểm tra").click().run()
        assert any(m.value == trial.explanation for m in app.markdown)
    assert len(attempts(tmp_path / "practice.sqlite3", topic)) == 3
    assert len(next(r for r in app.radio if r.label == "Bạn nghe thấy gì?").options) == 3
    next(b for b in app.button if b.label.startswith("Mở bài ")).click().run()
    assert app.selectbox(key="selected_skill").value == "sevenths"
    next(b for b in app.button if b.label == "Luyện tai · Chuyển hợp âm sau V7").click().run()
    assert app.selectbox(key="ear_topic").value == "Chuyển hợp âm sau V7" and not app.exception
