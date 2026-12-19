from pathlib import Path
from shutil import copyfile

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.ear_practice import EXERCISES
from coach.ear_training import TOPICS, attempts, make_trial, trial_choices


def power(x: np.ndarray) -> float:
    return float(np.mean(x ** 2))


def pitch(x: np.ndarray) -> int:
    return int(np.argmax(abs(np.fft.rfft(x * np.hanning(len(x)), n=16000))))


@pytest.mark.parametrize("level", (0, 1, 2))
@pytest.mark.parametrize("topic", EXERCISES)
def test_answer_matches_audible_signal(topic: str, level: int) -> None:
    seen = set()
    choices = trial_choices(topic, level)
    for index in range(48):
        trial = make_trial(topic, index, level)
        answer = trial.correct
        if answer in seen:
            continue
        seen.add(answer)
        a, b = [analyze(wav).samples[:, 0] for wav in trial.wav_pair()]
        assert power(a) == pytest.approx(power(b), rel=.001)
        if topic == "Phân loại hợp âm ba":
            root = pitch(a)
            spectrum = abs(np.fft.rfft(b))
            notes = np.flatnonzero((spectrum[1:-1] > spectrum[2:]) &
                                   (spectrum[1:-1] > spectrum[:-2]) &
                                   (spectrum[1:-1] > spectrum.max() * .5)) + 1
            steps = np.rint(12 * np.log2(notes / (2 * root)))
            assert list(steps) == [[0,4,7], [0,3,7], [0,3,6], [0,4,8]][answer]
        elif topic == "Thứ tự vòng hợp âm":
            original, changed = np.split(a, 4), np.split(b, 4)
            assert not np.allclose(original[1], original[2])
            for i, j in enumerate(([0,1,2,3], [0,2,1,3])[answer]):
                np.testing.assert_allclose(original[j], changed[i], atol=.00004)
        elif topic == "Bậc sáu trong điệu thức":
            chunks = np.split(b, 8 if level == 2 else 4)
            sixth = pitch(chunks[(3,2,4)[level]])
            assert 12 * np.log2(sixth / (2 * pitch(a))) == pytest.approx(8 + answer, abs=.12)
        elif topic == "Chu kỳ phách nhấn":
            energy = np.array([power(part) for part in np.array_split(b, 12)])
            peaks = np.flatnonzero(energy > .8 * max(energy))
            assert list(peaks) == list(range(0, 12, 3 + answer))
        elif topic == "Nhận biết nén động":
            dynamics = [10 * np.log10(power(x[:8000]) / power(x[8000:16000])) for x in (a,b)]
            assert dynamics[1-answer] == pytest.approx(18, abs=.05)
            assert dynamics[answer] == pytest.approx(6 + 12 / (4,2,1.4)[level], abs=.05)
        elif topic == "Màu bậc chín":
            spec_a, spec_b = [abs(np.fft.rfft(x*np.hanning(len(x)))) for x in (a, b)]
            low = np.flatnonzero(spec_a > .45*spec_a.max())[0]
            high = np.flatnonzero(spec_b > .45*spec_b.max())[-1]
            assert 12*np.log2(high/low) == pytest.approx((14, 13, 15)[answer], abs=.17)
        elif topic == "Hướng giải quyết bè dẫn":
            before, after = np.split(b, 2)
            def highest(x: np.ndarray) -> int:
                spec = abs(np.fft.rfft(x*np.hanning(len(x))))
                return int(np.flatnonzero(spec > .4*spec.max())[-1])
            assert 12*np.log2(highest(after)/highest(before)) == pytest.approx((1, -1)[answer], abs=.1)
        elif topic == "Phân biệt add9 và maj9":
            if not answer:
                np.testing.assert_array_equal(a, b)
            else:
                spec = abs(np.fft.rfft(a*np.hanning(len(a))))
                low = np.flatnonzero(spec > .45*spec.max())[0]/2
                residual = b-a*(np.dot(a, b)/np.dot(a, a))
                assert 12*np.log2(pitch(residual)/low) == pytest.approx((0, 11, 10)[answer], abs=.15)
        elif topic == "Tiếng tách ở mối nối":
            jumps = [abs(x[16000]-x[15999]) for x in (a, b)]
            assert jumps[answer] > 1.8*jumps[1-answer]
        elif topic == "Giảm âm xì vocal":
            ratios = []
            for x in (a, b):
                spec = abs(np.fft.rfft(x))**2
                ratios.append(spec[9600:14400].sum()/spec[:2000].sum())
            assert 10*np.log10(ratios[1-answer]/ratios[answer]) == pytest.approx((12, 7, 3)[level], abs=.05)
        elif topic == "Căn thời điểm bè đôi":
            # Only the higher layer moves. The difference is present before or after the common phrase.
            early = power(b[800:2400])
            late = power(b[7200:8800])
            assert (early > late) == (answer == 0)
            assert early+late > .0001 and power(a[800:2400]) == 0
        elif topic == "Dạng sóng synth":
            f = pitch(a)
            spec = abs(np.fft.rfft(b*np.hanning(len(b))))
            assert spec[4*f]/spec[2*f] == pytest.approx(.5 if answer == 2 else 0., abs=.001)
            assert spec[6*f]/spec[2*f] == pytest.approx((0., 1/3, 1/3, 1/9)[answer], abs=.001)
        elif topic == "Attack của synth":
            ratios = [power(x[8200:8750])/power(x[12500:13500]) for x in (a,b)]
            assert ratios[answer] < .4*ratios[1-answer]
        elif topic == "Lọc thông thấp":
            spectra = [abs(np.fft.rfft(x))**2 for x in (a,b)]
            ratios = [x[4000:].sum()/x.sum() for x in spectra]
            assert ratios[answer] < .7*ratios[1-answer]
        else:
            ratios = [power(x[8400:9400]) / power(x[13000:14000]) for x in (a,b)]
            assert ratios[answer] < .8 * ratios[1-answer]
        if len(seen) == len(choices):
            break
    assert seen == set(range(len(choices)))


@pytest.mark.parametrize("topic", ["Phân loại hợp âm ba", "Màu bậc chín", "Hướng giải quyết bè dẫn",
                                   "Phân biệt add9 và maj9", "Tiếng tách ở mối nối",
                                   "Giảm âm xì vocal", "Căn thời điểm bè đôi", "Dạng sóng synth",
                                   "Attack của synth", "Lọc thông thấp"])
def test_new_exercise_history_replay_and_return(tmp_path: Path, topic: str) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    app = AppTest.from_file(str(entry), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Luyện tai").run()
    app.selectbox(key="ear_topic").set_value(topic).run()
    for index in range(3):
        trial = make_trial(topic, index, 0)
        radio = next(r for r in app.radio if r.label == "Bạn nghe thấy gì?")
        radio.set_value(trial_choices(topic, 0)[trial.correct])
        next(b for b in app.button if b.label == "Kiểm tra").click().run()
        assert any(item.value == trial.explanation for item in app.markdown)
    assert len(attempts(tmp_path / "practice.sqlite3", topic)) == 3
    assert next(r for r in app.radio if r.label == "Bạn nghe thấy gì?").options == list(trial_choices(topic, 1))
    next(b for b in app.button if b.label.startswith("Mở bài ")).click().run()
    assert app.selectbox(key="selected_skill").value == TOPICS[topic].lesson
    assert not app.exception
