from io import BytesIO

import numpy as np
import pytest
import soundfile as sf

from coach.audio import Report, analyze
from coach.sound_checks import sound_measurement


def opposite_channels(signal: np.ndarray) -> Report:
    buf = BytesIO()
    sf.write(buf, np.column_stack((signal, -signal)), 16000, format="WAV", subtype="FLOAT")
    return analyze(buf.getvalue())


def test_patch_spectrum_uses_selected_note_and_both_channels() -> None:
    t = np.arange(16000)/16000
    stem = opposite_channels(.1*np.sin(2*np.pi*t*np.where(t < .5, 400, 2400)))
    assert sound_measurement("selection", stem, [0., .5])["upper_share_pct"] < .01
    assert sound_measurement("selection", stem, [.5, 1.])["upper_share_pct"] > 99.99
    with pytest.raises(ValueError, match="0,5"):
        sound_measurement("selection", stem, [.6, 1.1])


def test_patch_distinguishes_silent_tail_from_missing_onset() -> None:
    t = np.arange(16000)/16000
    stem = opposite_channels(.1*np.sin(2*np.pi*t*400)*(t < .2))
    values = sound_measurement("design", stem, [0., .5])
    assert values["tail_db"] is None and values["tail_rms"] == 0
    with pytest.raises(ValueError, match="100 ms"):
        sound_measurement("design", opposite_channels(stem.samples[::-1, 0]), [.5, 1.])
    for skill in ("design", "selection"):
        with pytest.raises(ValueError, match="quá nhỏ"):
            sound_measurement(skill, stem, [.5, 1.])
