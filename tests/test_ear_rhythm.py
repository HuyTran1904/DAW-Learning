from io import BytesIO

import numpy as np
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfiltfilt

from coach.ear_training import make_trial, trial_choices


def pulses(signal: np.ndarray, rate: int, hz: int) -> tuple[np.ndarray, np.ndarray]:
    band = butter(4, (hz-180, hz+180), btype="bandpass", fs=rate, output="sos")
    filtered = sosfiltfilt(band, signal)
    energy = np.convolve(filtered**2, np.ones(rate//100), mode="same")
    positions, _ = find_peaks(energy, height=.02*energy.max(), distance=.05*rate)
    return positions/rate, energy[positions]


def test_tempo_labels_match_wav_periods() -> None:
    topic = "Xác định BPM"
    for level in range(3):
        labels = trial_choices(topic, level)
        seen = set()
        for index in range(50):
            trial = make_trial(topic, index, level)
            if trial.correct in seen:
                continue
            seen.add(trial.correct)
            audio, rate = sf.read(BytesIO(trial.audio))
            bpm = int(labels[trial.correct].split()[0])
            for clip, expected in ((audio[:2*rate], 120), (audio[-2*rate:], bpm)):
                times, _ = pulses(clip, rate, 600)
                assert len(times) >= 3
                np.testing.assert_allclose(np.diff(times), 60/expected, atol=.001)
        assert seen == set(range(3+2*level))


def test_count_notes_inside_each_beat() -> None:
    for level in range(3):
        seen = set()
        for index in range(18):
            trial = make_trial("Chia phách", index, level)
            seen.add(trial.correct)
            audio, rate = sf.read(BytesIO(trial.audio))
            b = audio[-2*rate:]
            beats, _ = pulses(b, rate, 400)
            notes, _ = pulses(b, rate, 1800)
            divisions = (2, 3, 4, 6)[trial.correct]
            assert len(notes) == 4*divisions and len(beats) == 4
            np.testing.assert_allclose(np.diff(notes), np.mean(np.diff(beats))/divisions, atol=.001)
            np.testing.assert_allclose(notes[::divisions]-.0125, beats-.020, atol=.001)
        assert seen == set(range(2+level))


def test_offbeat_accent_changes_only_relative_level() -> None:
    for level, difference in enumerate((12, 6, 3)):
        seen = set()
        for index in range(8):
            trial = make_trial("Nhấn lệch phách", index, level)
            seen.add(trial.correct)
            audio, rate = sf.read(BytesIO(trial.audio))
            a, b = audio[:2*rate], audio[-2*rate:]
            beats, _ = pulses(b, rate, 400)
            times, baseline = pulses(a, rate, 1800)
            shifted, energy = pulses(b, rate, 1800)
            assert len(times) == 8
            np.testing.assert_allclose(times, shifted, atol=.001)
            np.testing.assert_allclose(times[::2]-.015, beats-.020, atol=.001)
            np.testing.assert_allclose(baseline/baseline[0], 1, atol=.01)
            measured = 10*np.log10(energy[1::2]/energy[::2])
            np.testing.assert_allclose(measured, difference if trial.correct else -difference, atol=.05)
        assert seen == {0, 1}
