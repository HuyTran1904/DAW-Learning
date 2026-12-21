"""Independent samples, retrieval and safety checks for the written two-tone lesson."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.mark.parametrize("question,low,high", [
    ("Hai âm 440 và 445 Hz", 440., 445.),
    ("Hai sóng sin 440 và 444 Hz chồng lên nhau", 440., 444.),
    ("Âm 440Hz và 442Hz tạo ra bao nhiêu phách mỗi giây?", 440., 442.),
    ("Hai nốt 500 và 504 Hz cùng lúc", 500., 504.),
    ("Hai âm 440 và 443 Hz phát chung có mấy nhịp phồng?", 440., 443.),
    ("Nếu bật chung hai sóng sin 220Hz và 222 Hz thì vì sao âm lúc to lúc nhỏ?", 220., 222.),
    ("Hai nốt 300 Hz và 300,5 Hz tạo phách gì?", 300., 300.5),
    ("Song sin 446hz va 440hz khi phat cung nhau", 440., 446.),
    ("Hai tần số gần nhau 440 Hz và 447 Hz nghe ra sao?", 440., 447.),
])
def test_two_known_frequencies_are_a_local_experiment(tmp_path: Path, question: str,
                                                       low: float, high: float) -> None:
    q = Question(question=question, local=True)
    answer = coach(q, root=tmp_path)
    assert answer.sources and answer.sources[0].id.startswith("unsw-beats:")
    assert answer.demo_seconds and len(answer.clips) == 2
    assert answer.mix_prompt and answer.practice and not answer.model_id
    assert not answer.observations and not answer.listen_window
    assert str(f"{high-low:g}").replace(".", ",") + " Hz" in answer.explanation
    assert answer.limitations and answer.verify
    assert any(c.text == answer.explanation and c.evidence == [answer.sources[0].id] for c in answer.claims)
    for clip, pitches in zip(answer.clips, ((low,), (low, high)), strict=True):
        rate, signal = wavfile.read(BytesIO(b64decode(clip.wav)))
        assert len(signal) == rate * answer.demo_seconds and signal.dtype == np.float32
        assert np.isfinite(signal).all() and np.max(np.abs(signal)) < .5
        # 2 s includes a complete cycle of the 0.5 Hz case.
        bins = np.abs(np.fft.rfft(signal[rate:3*rate]))
        assert tuple(np.flatnonzero(bins > bins.max() * .1) / 2) == pitches
    for prompt in ("Tại sao lại như vậy?", "Giải thích đơn giản hơn", "Ngày mai em nên học gì?"):
        follow = coach(Question(question=prompt, previous=answer.topic), root=tmp_path)
        assert follow.topic == answer.topic and follow.clips == answer.clips
    kb.remove("unsw-beats", tmp_path)
    assert not coach(Question(question="ôn kiến thức", previous=answer.topic), root=tmp_path).clips


@pytest.mark.parametrize("question", [
    "EQ giọng hát từ 440 đến 445 Hz", "Hai âm 440 và 445 kHz phát chung",
    "Hai âm 440, 442 và 445 Hz phát chung thế nào?", "Hai âm 440 và 500 Hz phát cùng nhau",
    "Hai âm − 440 và 445 Hz phát chung", "Hai âm 440 và 445 Hz từ giây trước phát chung",
    "Hai âm -440 và 445 Hz phát chung", "Hai âm 0 và 2 Hz phát chung",
    "Đo file của em tại giây 1 với hai âm 440 Hz và 443 Hz",
    "Đổi sample rate 44100 Hz sang 48000 Hz trong SciPy",
    "Sóng sin 440 và 440 Hz phát chung", "Phương trình có hai số 440 và 443 Hz",
])
def test_not_an_automatic_tone_generator(tmp_path: Path, question: str) -> None:
    reply = coach(Question(question=question), root=tmp_path)
    assert not reply.clips and not reply.demo_seconds


def test_challenge_and_bad_history_are_never_rendered(tmp_path: Path) -> None:
    for q in (Question(question="Hai âm 440 Hz và 443 Hz phát chung", context="ear"),
              Question(question="ôn kiến thức", previous="ref-beats-0-10"),
              Question(question="ôn kiến thức", previous="ref-beats-4400-900000")):
        assert not coach(q, root=tmp_path).clips
