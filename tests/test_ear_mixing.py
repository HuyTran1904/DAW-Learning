from datetime import date
from io import BytesIO
from pathlib import Path
from shutil import copyfile

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.ear_training import CHOICES, attempts, listening_totals, make_trial, trial_choices
from coach.ear_mixing import MIXING_EXERCISES


def rms(signal: np.ndarray) -> float:
    return float(np.sqrt(np.mean(signal**2)))


@pytest.mark.parametrize("level", range(3))
def test_frequency_boost_measured_against_unchanged_tones(level: int) -> None:
    topic = "Nhận diện tần số"
    options = trial_choices(topic, level)
    assert len(options) == (3,5,6)[level]
    found = set()
    for i in range(80):
        trial = make_trial(topic, i, level)
        if trial.correct in found:
            continue
        first, second = [sf.read(BytesIO(data))[0] for data in trial.wav_pair()]
        hz = np.array([125, 250, 500, 1000, 2000, 4000])
        change = 20*np.log10(abs(np.fft.rfft(second)[2*hz]) / abs(np.fft.rfft(first)[2*hz]))
        change -= np.median(change)
        boosted = int(np.argmax(change))
        assert options[trial.correct] == f"{hz[boosted]} Hz"
        assert change[boosted] == pytest.approx((9,6,3)[level], abs=.01)
        assert np.max(abs(np.delete(change, boosted))) < .01
        assert rms(first) == pytest.approx(rms(second), rel=.001)
        found.add(trial.correct)
        if len(found) == len(options):
            break
    assert found == set(range(len(options)))


@pytest.mark.parametrize("level", range(3))
def test_mono_identity_and_fold_down_spectrum(level: int) -> None:
    found = set()
    for i in range(12):
        trial = make_trial("Mono và stereo", i, level)
        clips = [sf.read(BytesIO(data))[0] for data in trial.wav_pair()]
        assert rms(clips[0]) == pytest.approx(rms(clips[1]), rel=.001)
        for j, data in enumerate(trial.wav_pair(mono=True)):
            clip = clips[j]
            mono, rate = sf.read(BytesIO(data))
            assert rate == 16000 and mono.shape == (32000,)
            assert np.array_equal(clip[:,0], clip[:,1]) == (j == trial.correct)
            np.testing.assert_allclose(mono, clip.mean(axis=1), atol=1/65536)
            assert rms(clip[:,0]) == pytest.approx(rms(clip[:,1]), rel=.001)
            spectrum = abs(np.fft.rfft(mono))
            low, high = sorted(np.argpartition(spectrum, -2)[-2:])
            assert high == 3*low
            expected = 0 if j == trial.correct else (-11.74, -3.84, -.85)[level]
            assert 20*np.log10(spectrum[high]/spectrum[low]) == pytest.approx(expected, abs=.02)
        found.add(trial.correct)
    assert found == {0, 1}


@pytest.mark.parametrize("topic", MIXING_EXERCISES)
def test_answer_matches_both_channels_of_rendered_wav(topic: str) -> None:
    for level in range(3):
        seen = set()
        for index in range(12):
            trial = make_trial(topic, index, level)
            samples, rate = sf.read(BytesIO(trial.audio), always_2d=True)
            a, b = samples[:2*rate], samples[-2*rate:]
            assert not np.any(samples[2*rate:-2*rate])
            np.testing.assert_allclose(rms(a), rms(b), rtol=.001)
            sign = 2*trial.correct-1
            if topic == "Tương phản động":
                def contrast(clip: np.ndarray) -> float:
                    return 20*np.log10(rms(clip[:rate//4]) / rms(clip[rate//2:3*rate//4]))
                assert contrast(a) == pytest.approx(10, abs=.01)
                assert contrast(b)-contrast(a) == pytest.approx(sign*(8,5,2)[level], abs=.01)
            elif topic == "Đuôi delay":
                def ratio(clip: np.ndarray) -> float:
                    dry = clip[round(.12*rate):round(.20*rate)]
                    echo = clip[round(.36*rate):round(.44*rate)]
                    return rms(echo)/rms(dry)
                assert ratio(a) == pytest.approx(.5, abs=.0002)
                assert ratio(b) == pytest.approx(.5+sign*(.28,.17,.08)[level], abs=.0002)
            elif topic == "Attack của compressor":
                # Compare onset to settled level, cancelling the preview gain.
                def transient(clip: np.ndarray) -> float:
                    return rms(clip[1600:1920])/rms(clip[4320:4640])
                assert sign*(transient(b)-transient(a)) > .05
            elif topic == "Release của compressor":
                # Slower recovery leaves the quiet segment lower relative to the loud note.
                def recovery(clip: np.ndarray) -> float:
                    return rms(clip[6000:6800])/rms(clip[3200:4000])
                assert sign*(recovery(a)-recovery(b)) > .01
            elif topic == "EQ dải giữa":
                spectrum_a = np.abs(np.fft.rfft(a[:,0]))
                spectrum_b = np.abs(np.fft.rfft(b[:,0]))
                low, mid, high = sorted(np.argpartition(spectrum_a, -3)[-3:])
                change = 20*np.log10(spectrum_b[[low, mid, high]] / spectrum_a[[low, mid, high]])
                assert change[0] == pytest.approx(change[2], abs=.01)
                assert change[1]-change[0] == pytest.approx(sign*(9, 5, 2)[level], abs=.01)
            elif topic == "Saturation":
                def third_harmonic(clip: np.ndarray) -> float:
                    spectrum = np.abs(np.fft.rfft(clip[:,0]))
                    peak = np.argmax(spectrum)
                    return spectrum[3*peak]/spectrum[peak]
                assert sign*(third_harmonic(b)-third_harmonic(a)) > .005
            elif topic == "Đuôi reverb":
                def decay(clip: np.ndarray) -> float:
                    return rms(clip[8000:11200])/rms(clip[3200:6400])
                assert sign*(decay(b)-decay(a)) > 0
            else:
                np.testing.assert_array_equal(a[:,0], a[:,1])
                expected = np.tan(np.pi/4 + sign*(.55,.30,.12)[level])
                assert rms(b[:,1])/rms(b[:,0]) == pytest.approx(expected, rel=.001)
            seen.add(trial.correct)
        assert seen == {0, 1}


@pytest.mark.parametrize("topic,lesson", [("Vị trí stereo","space"), ("Mono và stereo","bus_mix"),
                                          ("Nhận diện tần số","spectrum")])
def test_submission_and_lesson_navigation(tmp_path: Path, topic: str, lesson: str) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Luyện tai").run()
    app.selectbox(key="ear_topic").set_value(topic).run()
    assert not any("sau khi cộng mono" in c.label for c in app.checkbox)
    correct = make_trial(topic, 0, 0).correct
    next(r for r in app.radio if r.label == "Bạn nghe thấy gì?").set_value(CHOICES[topic][correct])
    next(b for b in app.button if b.label == "Kiểm tra").click().run()
    path = tmp_path / "practice.sqlite3"
    assert attempts(path, topic) == [(0, correct, correct)]
    assert listening_totals(path, date(2000,1,1), date(2100,1,1)) == [(topic,1,1)]
    next(c for c in app.checkbox if c.label == "Lặp A/B của câu đã chấm").check().run()
    assert len(app.get("iframe")) == 1 and len(app.get("audio")) == 1
    if topic == "Mono và stereo":
        next(c for c in app.checkbox if "sau khi cộng mono" in c.label).check().run()
        assert len(app.get("iframe")) == 2
    assert app.get("download_button") and not app.exception
    next(b for b in app.button if b.label.startswith("Mở bài ")).click().run()
    assert app.selectbox(key="selected_skill").value == lesson and not app.exception


@pytest.mark.parametrize("topic", CHOICES)
def test_synchronized_pair_is_identical_to_sequential_pcm(topic: str) -> None:
    trial = make_trial(topic, 2, 2)
    sequence, rate = sf.read(BytesIO(trial.audio), dtype="int16", always_2d=True)
    a, b = trial.wav_pair()
    for wav, expected in ((a,sequence[:2*rate]), (b,sequence[-2*rate:])):
        samples, clip_rate = sf.read(BytesIO(wav), dtype="int16", always_2d=True)
        assert clip_rate == rate
        np.testing.assert_array_equal(samples, expected)
