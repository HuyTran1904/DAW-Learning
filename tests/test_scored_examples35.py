"""The visible pitches and the local waveform refer to the same example."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach.knowledge import remove
from coach.mix_examples import RATE


def samples(wav: str) -> np.ndarray:
    rate, signal = wavfile.read(BytesIO(b64decode(wav)))
    assert rate == RATE and len(signal) == 3 * rate
    assert np.isfinite(signal).all() and .1 < abs(signal).max() <= .5
    return signal


def peak_hz(signal: np.ndarray) -> float:
    return float(np.argmax(np.abs(np.fft.rfft(signal * np.hanning(len(signal)), n=4 * RATE))) / 4)


def test_equal_divisions_span_one_octave(tmp_path: Path) -> None:
    original = coach(Question(question="19-tone"), root=tmp_path)
    assert original.mix_prompt and not original.clips
    reply = coach(Question(question="Nghe ví dụ A/B", previous=original.topic), root=tmp_path)
    assert len(reply.clips) == 2 and not reply.observations
    for clip, count in zip(reply.clips, (12, 19), strict=True):
        assert clip.harmony == [str(i) for i in range(count + 1)]
        signal = samples(clip.wav)
        for i in range(count + 1):
            lo, hi = (k * len(signal) // (count + 1) for k in (i, i+1))
            assert peak_hz(signal[lo:hi]) == pytest.approx(220 * 2 ** (i/count), abs=.4)
            assert signal[lo] == signal[hi-1] == 0


@pytest.mark.parametrize("text, symbol, a, b, before, after", [
    ("Đọc Bb7#9 trong jazz", "B♭7♯9", "C", "C♯", 523.25, 554.37),
    ("Hợp âm F♯7(♭5)", "F♯7♭5", "C♯", "C", 277.18, 261.63),
    ("G7 b9 hạ nốt nào?", "G7♭9", "A", "A♭", 440., 415.30),
    ("G#7#9", "G♯7♯9", "A♯", "A♯♯", 466.16, 493.88),
])
def test_written_note_is_audible_on_request(tmp_path: Path, text: str, symbol: str, a: str,
                                            b: str, before: float, after: float) -> None:
    intro = coach(Question(question=text), root=tmp_path)
    assert intro.symbol == symbol and not intro.clips
    q = Question(question="Nghe ví dụ A/B", previous=intro.topic, symbol=intro.symbol, local=True)
    demo = coach(q, root=tmp_path)
    assert demo.symbol == symbol and demo.sources == intro.sources
    assert not demo.observations and not demo.model_id
    assert symbol in demo.summary and symbol in demo.next_action
    assert not any("Mẫu nghe dùng Sol" in s for s in (demo.next_action, demo.mix_prompt))
    first, second = demo.clips
    assert first.harmony[1] == a and second.harmony[1] == b
    x, y = samples(first.wav), samples(second.wav)
    np.testing.assert_array_equal(x[:RATE], y[:RATE])
    assert peak_hz(x[RATE:2*RATE]) == pytest.approx(before, abs=.3)
    assert peak_hz(y[RATE:2*RATE]) == pytest.approx(after, abs=.3)
    assert np.std(x[2*RATE:]-y[2*RATE:]) > .01
    remove("mtlab-altered", tmp_path)
    denied = coach(q, root=tmp_path)
    assert not denied.clips and not denied.symbol and not denied.sources


@pytest.mark.parametrize("symbol, pitch", [("D♭maj13", 261.63), ("D♭13", 246.94), ("D♭m13", 246.94)])
def test_thirteenths_change_one_voice(tmp_path: Path, symbol: str, pitch: float) -> None:
    intro = coach(Question(question=symbol), root=tmp_path)
    assert intro.symbol == symbol
    follow = coach(Question(question="Tại sao lại như vậy?", previous=intro.topic, symbol=symbol), root=tmp_path)
    assert follow.symbol == symbol
    demo = coach(Question(question="Nghe ví dụ A/B", previous=follow.topic, symbol=follow.symbol), root=tmp_path)
    assert len(demo.clips) == 2 and symbol in demo.clips[1].harmony
    first, second = [samples(c.wav) for c in demo.clips]
    assert peak_hz(second[-RATE:] - first[-RATE:]) == pytest.approx(pitch, abs=.3)


def test_changing_subject_drops_symbol_and_ambiguous_alt_uses_default(tmp_path: Path) -> None:
    for text in ("G7alt", "G7#9 F7b5", "G13 và D13", "19-tone", "Đo peak tại giây 3"):
        reply = coach(Question(question=text, previous="ref-mtlab-altered", symbol="D7♯9"), root=tmp_path)
        assert not reply.symbol
    for previous in ("", "ref-mtlab-symbols", "ref-mtlab-altered"):
        invalid = coach(Question(question="Nghe ví dụ A/B", previous=previous, symbol="F7alt"), root=tmp_path)
        assert not invalid.symbol and all("F7" not in c.name for c in invalid.clips)
    ear = coach(Question(question="Nghe ví dụ A/B", context="ear", previous="ref-mtlab-altered",
                         symbol="F7♯9"), root=tmp_path)
    assert not ear.symbol and not ear.clips
