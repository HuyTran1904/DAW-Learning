"""Check literal notes and rendered PCM independently of the chord builder."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb

PROMPT = "Trong giọng Rê thứ, tại sao dùng hợp âm A thay cho Am?"


@pytest.mark.parametrize("key,major,minor,leading", [
    ("Rê", "A", "Am", "C#"), ("Mi", "B", "Bm", "D#"),
    ("Đô", "G", "Gm", "B"), ("Sol", "D", "Dm", "F#"),
    ("Fa", "C", "Cm", "E"), ("Fa thăng", "C#", "C#m", "E#"),
    ("Mi giáng", "Bb", "Bbm", "D"), ("Sol thăng", "D#", "D#m", "F##"),
])
def test_use_learner_key_instead_of_fixed_book_example(
    tmp_path: Path, key: str, major: str, minor: str, leading: str
) -> None:
    query = f"Trong giọng {key} thứ, tại sao dùng hợp âm {major} thay cho {minor}?"
    answer = coach(Question(question=query, daw="FL Studio"), root=tmp_path)
    assert answer.sources[0].id.startswith("mt-diatonicchordsinminor:")
    assert key in answer.summary and leading in answer.explanation
    assert answer.demo_seconds and len(answer.clips) == 2 and answer.mix_prompt
    assert not answer.model_id and not answer.observations
    assert answer.claims and answer.claims[0].evidence == [answer.sources[0].id]
    assert answer.limitations and answer.verify


def test_d_minor_raises_only_c_and_keeps_the_same_resolution(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    from coach.tutor import LocalOllama
    def offline(*args: object) -> None:
        raise ConnectionRefusedError("offline test")
    client=LocalOllama()
    monkeypatch.setattr(client,"_require_local",offline)
    a = coach(Question(question=PROMPT, local=True), root=tmp_path,client=client)
    assert not a.model_id and a.fallback
    assert "tự dựng mẫu nghe" in a.fallback
    assert len(a.clips) == 2 and a.demo_seconds == 3
    signals = []
    for i, clip in enumerate(a.clips):
        rate, audio = wavfile.read(BytesIO(b64decode(clip.wav)))
        assert audio.shape == (rate * 3,) and 0.1 < np.max(np.abs(audio)) < 0.9
        signals.append(audio)
        for offset, pitches in ((0, [220., (261.626, 277.183)[i], 329.628]),
                                (rate * 3 // 2, [293.665, 349.228, 440.])):
            frame = audio[offset + rate // 4:offset + rate * 5 // 4]
            spectrum = np.abs(np.fft.rfft(frame * np.hanning(rate)))
            assert all(abs(np.argmax(spectrum[int(f)-3:int(f)+4])+int(f)-3-f) < 1 for f in pitches)
            assert all(spectrum[round(f)] > spectrum.max() * 0.7 for f in pitches)
    assert np.array_equal(signals[0][rate * 3 // 2:], signals[1][rate * 3 // 2:])
    review = coach(Question(question="Tại sao lại như vậy?", previous=a.topic), root=tmp_path)
    assert review.topic == a.topic and review.clips == a.clips
    assert "C#" in review.explanation and "La thứ" not in review.summary
    kb.remove("mt-diatonicchordsinminor", tmp_path)
    revoked = coach(Question(question="Giải thích đơn giản hơn", previous=a.topic), root=tmp_path)
    assert not revoked.clips and not revoked.sources


def test_no_minor_demo_for_unrelated_comparison_or_ear_test(tmp_path: Path) -> None:
    wrong = coach(Question(question="Trong giọng Rê thứ hợp âm G khác Gm ở đâu?"), root=tmp_path)
    assert not wrong.topic.startswith("ref-minor-")
    ear = coach(Question(question=PROMPT, context="ear"), root=tmp_path)
    assert not ear.mix_prompt and not ear.topic.startswith("ref-minor-")


@pytest.mark.parametrize("text", [
    "Trong giọng Rê thứ hợp âm A thay cho Am được không?",
    "trong giong re thu, a thay cho am duoc khong?",
    "Trong gam D thứ, Am khác A ở đâu?",
])
def test_minor_spellings(text: str) -> None:
    from coach.chord_search import minor_dominant_key

    assert minor_dominant_key(text) == "D"


@pytest.mark.parametrize("text", [
    "Trong giọng Rê thứ và gam La thứ, A thay cho Am được không?",
    "Em học giọng La thứ, có dùng E được không?",
    "Trong gam Mi thứ có dùng Bm và Bb không?",
    "Trong giọng Rê thứ, A/C# khác Am thế nào?",
    "Trong giọng Rê thứ, dùng A hay Am, hay mượn C trưởng?",
])
def test_no_unambiguous_comparison(text: str) -> None:
    from coach.chord_search import minor_dominant_key

    assert minor_dominant_key(text) is None

def test_pronoun_before_minor_question_does_not_add_a_chord(tmp_path: Path) -> None:
    question = "Em là người mới học. Trong giọng La thứ, sao lại dùng E thay cho Em?"
    answer = coach(Question(question=question, daw="FL Studio"), root=tmp_path)
    assert answer.topic == "ref-minor-a"
    assert len(answer.clips) == 2 and "G#" in answer.explanation
