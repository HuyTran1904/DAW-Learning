"""User-selected ninth chords must keep the root and quality in both audio examples."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge


@pytest.mark.parametrize("question,symbol,notes,added", [
    ("Ky hieu d9 thi bam nhung phim nao?", "D9", "D – F♯ – A – C – E", 64),
    ("Hợp âm Ebmaj9", "E♭maj9", "E♭ – G – B♭ – D – F", 65),
    ("Viết hợp âm F#m9", "F♯m9", "F♯ – A – C♯ – E – G♯", 68),
    ("Khác nhau giữa Dmaj7 và Dmaj9 là gì?", "Dmaj9", "D – F♯ – A – C♯ – E", 64),
])
def test_ninth_notes_follow_the_written_symbol(tmp_path: Path, question: str, symbol: str,
                                              notes: str, added: int) -> None:
    intro = coach(Question(question=question, daw="FL Studio"), root=tmp_path)
    assert intro.symbol == symbol and symbol in intro.summary and notes in intro.next_action
    assert not intro.clips and not intro.observations and intro.mix_prompt
    assert {intro.summary, intro.next_action, intro.verify, intro.explanation} <= {c.text for c in intro.claims}
    why = coach(Question(question="Tại sao lại như vậy?", previous=intro.topic, symbol=intro.symbol), root=tmp_path)
    assert why.symbol == intro.symbol and notes in why.next_action
    listen = coach(Question(question="Nghe ví dụ A/B", previous=why.topic, symbol=why.symbol), root=tmp_path)
    a, b = listen.clips
    assert b.harmony[-1] == symbol and a.harmony[-1] == symbol[:-1] + "7"
    ra, x = wavfile.read(BytesIO(b64decode(a.wav)))
    rb, y = wavfile.read(BytesIO(b64decode(b.wav)))
    assert ra == rb and x.shape == y.shape
    assert np.array_equal(x[:ra * 2], y[:ra * 2])
    assert not np.array_equal(x[ra * 2:], y[ra * 2:])
    frequency = 440 * 2 ** ((added - 69) / 12)
    spectrum = np.abs(np.fft.rfft(y[:ra]))
    assert abs(np.argmax(spectrum) - frequency) <= 1


def test_ninth_requires_the_current_source_and_an_unambiguous_chord(tmp_path: Path) -> None:
    intro = coach(Question(question="Bấm những phím nào cho D9?"), root=tmp_path)
    assert intro.symbol == "D9"
    for text in ("D9 hay F9", "D9.wav", "D9/F#", "D7b9", "D9 và Fmaj7"):
        assert coach(Question(question=text), root=tmp_path).symbol != "D9"
    knowledge.remove(intro.sources[0].id.split(":")[0], tmp_path)
    unavailable = coach(Question(question="Nghe ví dụ A/B", previous=intro.topic, symbol=intro.symbol), root=tmp_path)
    assert not unavailable.clips and not unavailable.symbol

@pytest.mark.parametrize("symbol", ["D9/F#", "G9.wav", "F9 D7", "G7b9", "Gb9 and D9", "BbM9"])
def test_reject_ambiguous_ninth_and_non_chord_tokens(symbol: str) -> None:
    from coach.chord_search import ninth_chord
    assert ninth_chord(symbol, "mt-howtowritejazzchords") is None
    assert ninth_chord("D9", "fl-record") is None
