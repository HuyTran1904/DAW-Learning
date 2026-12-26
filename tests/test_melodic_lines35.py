"""Measure actual generated WAVs for transposed melodic lines."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.mark.parametrize(("query", "sid", "names", "midi"), [
    ("Sol qua La đến Si thì La là nốt gì?", "mt-passingtones", ["G4", "A4", "B4"], (67, 69, 71)),
    ("Từ Fa qua Mi tới Rê trên nền Rê thứ", "mt-passingtones", ["F4", "E4", "D4"], (65, 64, 62)),
    ("Từ Rê giáng xuống Đô rồi trở về Rê giáng", "mt-neighbortones", ["D♭4", "C4", "D♭4"], (61, 60, 61)),
    ("Đàn Si lên Đô rồi quay ngay về Si", "mt-neighbortones", ["B4", "C5", "B4"], (71, 72, 71)),
    ("Tu Do qua Re den Mi thi Re la not gi", "mt-passingtones", ["C4", "D4", "E4"], (60, 62, 64)),
])
def test_transposed_lesson_waveform_and_recall(
    tmp_path: Path, query: str, sid: str, names: list[str], midi: tuple[int, ...],
) -> None:
    response = coach(Question(question=query, daw="FL Studio"), root=tmp_path)
    assert response.sources and response.sources[0].id.startswith(sid + ":")
    assert response.demo_seconds == 3 and not response.observations and not response.model_id
    assert response.verify and response.limitations and response.practice and response.mix_prompt
    a, b = response.clips
    assert a.harmony == [names[0], "·", names[2]] and b.harmony == names
    rate, x = wavfile.read(BytesIO(b64decode(a.wav)))
    rate_b, y = wavfile.read(BytesIO(b64decode(b.wav)))
    assert rate == rate_b == 24000 and len(x) == len(y) == 3 * rate
    assert np.max(abs(y)) < 1 and np.isfinite(y).all()
    assert not x[rate:2*rate].any()
    np.testing.assert_array_equal(x[:rate], y[:rate])
    np.testing.assert_array_equal(x[2*rate:], y[2*rate:])
    for part, pitch in zip(np.split(y, 3), midi, strict=True):
        hz = int(np.argmax(abs(np.fft.rfft(part))))
        assert hz == pytest.approx(440*2**((pitch-69)/12), abs=.51)
    more = coach(Question(question="Tại sao lại như vậy?", previous=response.topic), root=tmp_path)
    assert more.topic == response.topic and more.clips == response.clips
    assert more.explanation != response.explanation
    kb.remove(sid, tmp_path)
    kb.rollback(tmp_path)
    gone = coach(Question(question="Tại sao lại như vậy?", previous=response.topic), root=tmp_path)
    assert not gone.sources and not gone.clips


@pytest.mark.parametrize("key", ["ref-line-c-cs-d", "ref-line-e-f-g-a", "ref-line-c-d-f", "ref-line-c-zzz-c"])
def test_invalid_lines_never_replay(tmp_path: Path, key: str) -> None:
    reply = coach(Question(question="ôn kiến thức", previous=key), root=tmp_path)
    assert not reply.clips and not reply.sources
