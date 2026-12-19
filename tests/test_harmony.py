from io import BytesIO
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.audio import analyze
from coach.harmony import NOTE_NAMES, sustained_triad
from coach.lesson_audio import lesson_demo


def samples(notes: tuple[int, ...], rate: int = 16000) -> np.ndarray:
    t = np.arange(rate) / rate
    return sum(.12*np.sin(2*np.pi*440*2**((n-69)/12)*t) for n in notes)


def recording(x: np.ndarray, rate: int = 16000):
    data = BytesIO()
    sf.write(data, x, rate, format="WAV", subtype="FLOAT")
    return analyze(data.getvalue())


@pytest.mark.parametrize("third,quality", [(3,"thứ"), (4,"trưởng")])
def test_all_roots_and_first_inversions(third: int, quality: str) -> None:
    for root in range(48, 60):
        notes = (root+third, root+7, root+12)
        signal = samples(notes)
        result = sustained_triad(recording(np.column_stack((signal, -signal))), 0)
        assert result is not None
        assert (result.root, result.quality, result.notes) == (NOTE_NAMES[root % 12], quality, notes)


def test_withhold_unstable_or_ambiguous_triad() -> None:
    chord = samples((60,64,67))
    t = np.arange(16000)/16000
    harmonic_note = sum(np.sin(2*np.pi*110*k*t) / k for k in range(1,9))
    for signal in (chord[:4000], chord*.001, samples((60,67)), samples((60,64,67,70)), harmonic_note,
                   np.random.default_rng(1).normal(0,.1,16000),
                   np.r_[chord[:8000], samples((60,63,67))[8000:]]):
        assert sustained_triad(recording(signal), 0) is None
    with pytest.raises(ValueError):
        sustained_triad(recording(chord), float("nan"))


def test_academy_demo_in_analyzer(tmp_path: Path) -> None:
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    with patch("streamlit.file_uploader", return_value=BytesIO(lesson_demo("harmony"))):
        # A fresh Windows install can take over three seconds to load the DSP stack.
        app = AppTest.from_file(str(entry), default_timeout=20).run()
        app.button(key="studio-page-Audio Analyzer").click().run(timeout=30)
        next(s for s in app.selectbox if s.label == "Chọn phép đo").set_value("Hợp âm ba giữ đều").run()
        assert any("C trưởng" in m.value for m in app.markdown)
        next(n for n in app.number_input if n.label == "Bắt đầu đoạn hợp âm (giây)").set_value(2.25).run()
        assert any("C thứ" in m.value for m in app.markdown) and not app.exception
